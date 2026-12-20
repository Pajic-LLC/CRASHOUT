"""Private visual-only skywalk composition check against one wide reference photograph."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import statistics

from PIL import Image, ImageChops, ImageDraw


GRID = (384, 216)
MASSES = ("left", "right")
VIEWS = {"open_sky": (*MASSES, "sky_aperture"),
         "layered_crossing": (*MASSES, "canopy", "bridge")}
BANDS = (0.48, 0.60, 0.72)
SILHOUETTE_X = (0.08, 0.16, 0.24, 0.32, 0.40, 0.60, 0.68, 0.76, 0.84, 0.92)
RULES = {"mass_iou": .48, "mass_center": .065, "mass_height": .08,
         "skyline_mae": .065, "center_gap": .075, "canopy_center": .08,
         "canopy_area": .065, "layer_order": .025}


def polygon(points):
    if (not isinstance(points, list) or not 3 <= len(points) <= 25 or
        any(not isinstance(p,list) or len(p)!=2 or any(
            type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1
            for v in p) for p in points) or len({tuple(p) for p in points}) != len(points)):
        raise ValueError("Each landmark requires unique normalized polygon vertices")
    w,h=GRID
    bitmap=Image.new("L",GRID)
    ImageDraw.Draw(bitmap).polygon([(round(x*(w-1)),round(y*(h-1))) for x,y in points],fill=255)
    return bitmap


def combined_mask(polygons):
    if not isinstance(polygons,list) or not 1 <= len(polygons) <= 4:
        raise ValueError("Use one to four separate silhouette polygons per landmark")
    bitmap=Image.new("L",GRID)
    for outline in polygons:
        part=polygon(outline)
        if fraction(part) < .001:
            raise ValueError("Each silhouette polygon must cover a visible part of the frame")
        bitmap=ImageChops.lighter(bitmap,part)
    if not .005 <= fraction(bitmap) <= .65:
        raise ValueError("Landmark is missing or covers too much of the frame")
    return bitmap


def centre(bitmap):
    w,h=GRID
    bounds=bitmap.getbbox()
    pixels=bitmap.load()
    xy=[(x/(w-1),y/(h-1)) for y in range(bounds[1],bounds[3])
        for x in range(bounds[0],bounds[2]) if pixels[x,y]]
    return [statistics.mean(p[i] for p in xy) for i in (0,1)]


def fraction(bitmap):
    return bitmap.histogram()[255]/math.prod(GRID)


def skyline(left, right):
    w,h=GRID
    union=ImageChops.lighter(left,right)
    table=union.load()
    return {f"{x:.2f}": next((y/(h-1) for y in range(h) if table[round(x*(w-1)),y]),None)
            for x in SILHOUETTE_X}


def gaps(left,right):
    w,h=GRID
    a,b=left.load(),right.load()
    widths={}
    for y in BANDS:
        row=round(y*(h-1))
        end=[x for x in range(w) if a[x,row]]
        start=[x for x in range(w) if b[x,row]]
        widths[f"{y:.2f}"] = max(0,min(start)-max(end)-1)/(w-1) if end and start else None
    return widths


def silhouette_metrics(view,masks):
    if centre(masks["left"])[0] >= .5 or centre(masks["right"])[0] <= .5:
        raise ValueError("Labels must refer to screen left and right, not a real route")
    h=GRID[1]
    summaries={p: dict(center=centre(masks[p]), area=fraction(masks[p]),
                       apparent_height=(masks[p].getbbox()[3]-masks[p].getbbox()[1])/h,
                       roof_from_top=masks[p].getbbox()[1]/h) for p in VIEWS[view]}
    roof=skyline(masks["left"],masks["right"])
    open_centre=gaps(masks["left"],masks["right"])
    if (sum(v is not None for v in roof.values())<6 or
        sum(v is not None for v in open_centre.values())<2):
        raise ValueError("Incomplete visual anchors; use a wide view showing both side masses")
    return dict(parts=summaries, skyline=roof, center_gap=open_centre)


def load(photo_path, annotation_path):
    obj=json.loads(annotation_path.read_text(encoding="utf-8"))
    if (set(obj) != {"version","view","image_sha256","size","landmarks"} or obj["version"] != 1 or
        obj["view"] not in VIEWS):
        raise ValueError("Expected a version-1 private outdoor alignment view")
    view=obj["view"]
    with photo_path.open("rb") as f:
        actual=hashlib.file_digest(f,"sha256").hexdigest()
    if obj["image_sha256"] != actual:
        raise ValueError("Annotation does not match its exact source image")
    with Image.open(photo_path) as photo:
        if list(photo.size)!=obj["size"] or photo.width<640 or photo.height<360:
            raise ValueError("Expected a correctly labeled wide, uncropped image canvas")
        photo.verify()
    with Image.open(photo_path) as photo:
        if photo.getexif().get(274,1)!=1:
            raise ValueError("Normalize orientation before annotating a photo")
        sample=photo.convert("RGB")
        sample.thumbnail(GRID)
        if max(hi-lo for lo,hi in sample.getextrema())<8:
            raise ValueError("Blank or featureless source image")
    marks=obj["landmarks"]
    if set(marks)!=set(VIEWS[view]) or any(set(marks[k])!={"label","polygons"} for k in VIEWS[view]):
        raise ValueError("Record exactly the visual landmarks for the selected view")
    labels={p: marks[p]["label"] for p in VIEWS[view]}
    if any(not isinstance(t,str) or not 2<=len(t)<=80 for t in labels.values()) or len(set(labels.values()))!=len(VIEWS[view]):
        raise ValueError("Use distinct short visual labels to identify the landmarks")
    return view,obj["size"],obj["image_sha256"],labels,{p:combined_mask(marks[p]["polygons"]) for p in VIEWS[view]}


def compare(a,b):
    view,size_a,sha_a,la,ma=a
    other,size_b,sha_b,lb,mb=b
    if view!=other:
        raise ValueError("Do not compare open-sky and layered-crossing views")
    if sha_a==sha_b:
        raise ValueError("Reference and candidate must be distinct exact images")
    if abs(size_a[0]/size_a[1]-size_b[0]/size_b[1])>.02:
        raise ValueError("Compare the same frame aspect, not independently cropped layouts")
    if la!=lb:
        raise ValueError("Different left/right/canopy visual identities")
    aa,bb=(silhouette_metrics(view,m) for m in (ma,mb))
    flags=[]
    for p in MASSES:
        overlap=fraction(ImageChops.darker(ma[p],mb[p]))
        union=fraction(ImageChops.lighter(ma[p],mb[p]))
        if overlap/union < RULES["mass_iou"]:
            flags.append(f"{p}_silhouette_overlap")
        a1,b1=aa["parts"][p],bb["parts"][p]
        if math.dist(a1["center"],b1["center"]) > RULES["mass_center"]:
            flags.append(f"{p}_screen_center")
        if max(abs(a1[k]-b1[k]) for k in ("apparent_height","roof_from_top")) > RULES["mass_height"]:
            flags.append(f"{p}_apparent_height")
    # Losing a skyline anchor is a discrepancy, not a sample to silently omit.
    roofs=aa["skyline"],bb["skyline"]
    diffs=[abs(x-y) if x is not None and y is not None else .20 for x,y
           in zip(*[m.values() for m in roofs]) if x is not None or y is not None]
    roof_mean=statistics.mean(diffs)
    if roof_mean > RULES["skyline_mae"]:
        flags.append("skyline_contour")
    ra,rb=aa["center_gap"],bb["center_gap"]
    gap_errors={v:abs(ra[v]-rb[v]) if ra[v] is not None and rb[v] is not None else
                (None if ra[v] is rb[v] else .20) for v in ra}
    if any(v is not None and v > RULES["center_gap"] for v in gap_errors.values()):
        flags.append("visual_center_width")
    for part in VIEWS[view][2:]:
        c1,c2=aa["parts"][part],bb["parts"][part]
        if math.dist(c1["center"],c2["center"])>RULES["canopy_center"] or (
                abs(c1["area"]-c2["area"])>RULES["canopy_area"]):
            flags.append(f"{part}_framing")
    if view=="layered_crossing":
        def layer_spacing(profile):
            return profile["parts"]["bridge"]["center"][1]-profile["parts"]["canopy"]["center"][1]
        if layer_spacing(aa)<RULES["layer_order"]:
            raise ValueError("Reference does not visibly separate the upper canopy and lower bridge")
        if layer_spacing(bb)<RULES["layer_order"]:
            flags.append("crossing_layers_not_separate")
    return dict(view=view,status="framing_mismatch" if flags else "needs_visual_review",
                flags=flags, thresholds=RULES, reference=aa, candidate=bb,
                reference_sha256=sha_a, candidate_sha256=sha_b,
                skyline_normalized_error=roof_mean, center_width_normalized_error=gap_errors)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("reference","reference-annotation","candidate","candidate-annotation","output"):
        parser.add_argument(f"--{name}",type=Path,required=True)
    args=parser.parse_args()
    result=compare(load(args.reference,args.reference_annotation),
                   load(args.candidate,args.candidate_annotation))
    with args.output.open("x",encoding="utf-8") as out:
        json.dump(result,out,indent=2,allow_nan=False)
        out.write("\n")
    return 2 if result["flags"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
