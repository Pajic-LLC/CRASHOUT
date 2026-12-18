"""Real VICE host test with two synthetic entities. Never loads a game map."""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(vice):
    def invoke(*args):
        r = subprocess.run([str(vice), *map(str, args)], capture_output=True, text=True, timeout=180)
        if r.returncode:
            raise RuntimeError(r.stdout + r.stderr)
        return json.loads(r.stdout)["data"], r.stderr

    with tempfile.TemporaryDirectory(prefix="radio-pin-") as d:
        root = Path(d)
        for path in ("game", "assets/audio", "assets/worlds", "assets/meshes"):
            (root / path).mkdir(parents=True)
        def write(path, text):
            (root / path).write_text(text, encoding="utf-8")
        write("radio.viceproj", """vice-project 1
id a9000000-0000-4000-8000-000000000010
name "Radio contract"
game_name "Radio contract"
game_target "radio-contract"
assets "assets"
startup_world "worlds/test.vworld"
""")
        write("assets/meshes/marker.vmesh", """vice-mesh-source 2
name radio_marker
id a9000000-0000-4000-8000-000000000011
vertex 0 0 0 1 1 1 0 0 1 0 0
vertex 1 0 0 1 1 1 0 0 1 1 0
vertex 0 1 0 1 1 1 0 0 1 0 1
triangle 0 1 2
""")
        write("assets/worlds/test.vworld", """vice-world-source 1
resource a9000000-0000-4000-8000-000000000011
resource c9000000-0000-4000-8000-0000000020d3
region 1 10 0 0 0 0 0 0 full none
entity a9000000-0000-4000-8000-000000000001 spatial 0 0 0 1 transform 0 0 0 1 1 1 1 resource render_mesh a9000000-0000-4000-8000-000000000011 audio_emitter c9000000-0000-4000-8000-0000000020d3 0 0.5 1 2 30 0 1
entity a9000000-0000-4000-8000-000000000002 spatial 0 1 -6 1 transform 0 0 0 1 1 1 1 camera perspective 60 0.05 100 primary
""")
        for name in ("radio-drift.wav", "radio-drift.vsound"):
            shutil.copyfile(ROOT / "assets/audio" / name, root / "assets/audio" / name)
        for name in ("radio_emitter.hpp", "radio_wheel.hpp", "radio_catalog.generated.hpp"):
            shutil.copyfile(ROOT / "game" / name, root / "game" / name)
        write("game/game.cpp", """#include "radio_emitter.hpp"
#include "radio_wheel.hpp"
#include "radio_catalog.generated.hpp"
#include <cstdio>
#include <cstring>
using namespace vice::runtime::module;
class Probe final : public Game {
public:
  bool on_start(Context &ctx) override {
    struct Dial {
      int station = -1;
      bool available(int index) const {return index >= 0 && index < 8 && crashout_radio_catalog::slots[index].count;}
      void select(int index) {station = index;}
    } dial;
    crashout_radio::Wheel wheel;
    wheel.begin(crashout_radio::Owner::pad,-1);
    wheel.aim(0,1,dial);
    wheel.finish(crashout_radio::Owner::pad,dial);
    if(dial.station!=0 || std::strcmp(crashout_radio_catalog::tracks[crashout_radio_catalog::slots[0].first].title,"After the Drawbridge")) return false;
    EntityId emitter{};
    emitter.bytes[0]=0xa9; emitter.bytes[6]=0x40; emitter.bytes[8]=0x80; emitter.bytes[15]=1;
    RenderMeshPose pose{}; pose.position[0]=3.0; pose.position[2]=-2.0;
    if(crashout::radio::tune_emitter(ctx, emitter, pose, 0.5f, true, true)!=Result::success) return false;
    EntitySnapshot entity{}; AudioSnapshot audio{};
    if(ctx.read_entity(emitter, entity)!=Result::success || entity.position[0]!=3.0 || entity.position[2]!=-2.0) return false;
    if(ctx.read_audio(emitter,audio)!=Result::success || !audio.playing || audio.gain!=0.5f) return false;
    wheel.begin(crashout_radio::Owner::pad,dial.station);
    wheel.choose_off();
    wheel.finish(crashout_radio::Owner::pad,dial);
    if(dial.station!=-1) return false;
    if(crashout::radio::tune_emitter(ctx, emitter, pose, 0.5f, false)!=Result::success ||
       ctx.read_audio(emitter,audio)!=Result::success || audio.playing) return false;
    if(crashout::radio::tune_emitter(ctx, {}, pose, 0.5f, true)==Result::success) return false;
    std::fputs("RADIO_HOST_VERIFIED\\n",stderr);
    return true;
  }
};
VICE_GAME_MODULE(Probe)
""")
        invoke("world", "validate", root / "assets/worlds/test.vworld")
        built, _ = invoke("project", "build", root / "radio.viceproj")
        simulated, stderr = invoke("runtime", "simulate", built["game_executable"], 4, root / "test.vworldc")
        if "RADIO_HOST_VERIFIED" not in stderr or simulated["entities"] != 2 or not (root / "test.vworldc").is_file():
            raise AssertionError(f"radio receiver did not report a verified round trip: {simulated}, {stderr}")
        print("PASS: pad wheel selected real Drift metadata, emitter moved, played, stopped and rejected invalid ID; native host, no physical audio/output.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vice", type=Path, required=True)
    check(parser.parse_args().vice.resolve())
