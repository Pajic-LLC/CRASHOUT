"""Install authored motion clips without replacing the game rig or its skin bindings."""
import argparse
import json
from pathlib import Path
import shlex
import struct
import subprocess


def uniform(values):
    if max(values)-min(values) > 1e-4:
        raise ValueError(f"Unexpected nonuniform bone scale {values}")
    return [sum(values)/3]*3


def normalize_gltf(source, target):
    data = source.read_bytes()
    length = struct.unpack_from("<I",data,12)[0]
    doc = json.loads(data[20:20+length])
    buffer = bytearray(data[28+length:])
    for node in doc["nodes"]:
        if "scale" in node:
            node["scale"] = uniform(node["scale"])
    clips = {"walk","jog","sprint"}
    doc["animations"] = [clip for clip in doc["animations"] if clip["name"] in clips]
    for animation in doc["animations"]:
        for channel in animation["channels"]:
            if channel["target"]["path"] != "scale":
                continue
            accessor = doc["accessors"][animation["samplers"][channel["sampler"]]["output"]]
            view = doc["bufferViews"][accessor["bufferView"]]
            start = view.get("byteOffset",0)+accessor.get("byteOffset",0)
            stride = view.get("byteStride",12)
            for i in range(accessor["count"]):
                offset = start+i*stride
                scale = struct.unpack_from("<3f",buffer,offset)
                struct.pack_into("<3f",buffer,offset,*uniform(scale))
    doc = json.dumps(doc,separators=(",",":")).encode()
    doc += b" "*(-len(doc)%4)
    chunks = struct.pack("<I4s",len(doc),b"JSON")+doc+struct.pack("<I4s",len(buffer),b"BIN\0")+buffer
    target.write_bytes(struct.pack("<4sII",b"glTF",2,12+len(chunks))+chunks)


def parse(path):
    header, nodes, clips = [], [], {}
    for line in path.read_text().splitlines():
        if line.startswith("node "):
            nodes.append(shlex.split(line)[1])
        if line.startswith("clip "):
            name = shlex.split(line)[1]
            clips[name] = [line]
        elif clips:
            clips[name].append(line)
        else:
            header.append(line)
    return header,nodes,clips


def merge(base, imported, output):
    header, base_nodes, base_clips = parse(base)
    _, motion_nodes, motion_clips = parse(imported)
    mapped = {index:base_nodes.index(name) for index,name in enumerate(motion_nodes)
              if name in base_nodes}
    walk, jog, sprint = [], [], []
    for name, result in (("walk",walk),("jog",jog),("sprint",sprint)):
        clip = motion_clips[name]
        result.append(clip[0])
        for line in clip[1:]:
            words = line.split(maxsplit=2)
            if len(words) == 3 and words[0] == "track" and int(words[1]) in mapped:
                result.append(f"track {mapped[int(words[1])]} {words[2]}")
        if len(result) < 50:
            raise ValueError(f"Invalid binding count for {name}")
    output.write_text("\n".join([*header,*base_clips["idle"],*walk,*base_clips["ride"],
                                 *jog,*sprint])+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vice",type=Path,required=True)
    parser.add_argument("--glb",type=Path,required=True)
    parser.add_argument("--scratch",type=Path,required=True)
    parser.add_argument("--base",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    args.scratch.mkdir(parents=True,exist_ok=True)
    normalized = args.scratch/"uniform.glb"
    imported = args.scratch/"imported"
    normalize_gltf(args.glb,normalized)
    subprocess.run([args.vice,"rig","import",normalized,imported,
                    "c9000000-0000-4000-8000-000000000834",
                    "c9000000-0000-4000-8000-000000000001"],check=True)
    merge(args.base,imported/"character.vrig",args.output)


if __name__ == "__main__":
    main()
