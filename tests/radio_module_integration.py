"""Cook and exercise the production radio adapter on a neutral platform with a seat."""
import argparse
import json
import subprocess
import tempfile
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import vehicle_radio as radio


def check(vice):
    def run(*args):
        r=subprocess.run([str(vice),*map(str,args)],capture_output=True,text=True,timeout=240)
        if r.returncode: raise RuntimeError(r.stdout+'\n'+r.stderr)
        return json.loads(r.stdout)['data'],r.stderr

    with tempfile.TemporaryDirectory(prefix='radio-cabin-') as tmp:
        dst=Path(tmp)
        def write(name,data):
            path=dst/name;path.parent.mkdir(exist_ok=True,parents=True)
            if isinstance(data,str): data=data.encode()
            path.write_bytes(data)
        world="""vice-world-source 1
region 1 10 0 0 0 0 0 0 full none
entity c9000000-0000-4000-8000-000000000001 spatial 0 1 1 1 character 1.8 0.3 70 100 0.872664626 0.4 0.5 0 0 0 0 0 0 0
entity c9000000-0000-4000-8000-000000000002 spatial 0 1 0 1 transform 0 0 0 1 1.7 0.5 3.6 rigid_box dynamic 0.5 0.5 0.5 0 0 0 0 0 0 0 0 continuous solid vehicle 2.5 1.5 0 0.32 0.5 30000 3500 6000 12000 4000 0.5 1 1 0 0 0
entity b9000000-0000-4000-8000-000000000003 spatial 0 -0.5 0 1 transform 0 0 0 1 30 1 30 rigid_box static 0.5 0.5 0.5 0 0 0 0 0 0 0.5 0 discrete solid
entity b9000000-0000-4000-8000-000000000004 spatial 0 2 -6 1 transform 0 0 0 1 1 1 1 camera perspective 60 0.05 100 primary
"""
        write('cabin.viceproj','vice-project 1\nid b9000000-0000-4000-8000-000000000005\nname "Cabin"\ngame_name "Cabin"\ngame_target "cabin"\nassets "assets"\nstartup_world "worlds/first_block.vworld"\n')
        manifest=json.loads((ROOT/'build-inputs.json').read_text())
        bank={p:(ROOT/p).read_bytes() for p in manifest['files']
              if p.startswith('game/radio_') or p.startswith('assets/audio/radio-')}
        bank[radio.WORLD]=world.encode()
        radio.apply(ROOT,bank)
        for name,data in bank.items(): write(name,data)
        write('game/game.cpp','''#include "radio_module.hpp"
#include <cstdio>
#include <cmath>
using namespace vice::runtime::module;
namespace r = crashout::radio;
static int updates=0, passthrough=0;
class Base final : public Game {
public:
  bool on_start(Context &c) override {
    auto state=c.attach_character(r::id(1),r::id(2),{0,0,0},5);
    if(state!=Result::success) std::fprintf(stderr,"attach result %u\\n",(unsigned)state);
    return state==Result::success;
  }
  void on_update(Context &,double) override { ++updates; }
  void on_event(Context &,const Event &) override { ++passthrough; }
};
class Test final : public Game {
    r::WithRadio<Base> game; int tick=0;
    void key(Context& c, Key key, bool down) { Event e; e.kind=EventKind::key;e.code=(unsigned)key;e.flags=down;game.on_event(c,e); }
public:
    bool on_start(Context &c) override {return game.on_start(c);}
    void on_frame(Context &c,Frame &f) override {game.on_frame(c,f);}
    void on_update(Context &c,double dt) override {
      ++tick;
      if(tick==1){ key(c,Key::t,true);key(c,Key::right,true);key(c,Key::t,false); }
      if(tick==2){ key(c,Key::t,true);key(c,Key::digit_0,true);key(c,Key::t,false); }
      game.on_update(c,dt);
      AudioSnapshot a{};EntitySnapshot source{},car{};
      auto src=r::id(crashout_radio_catalog::tracks[0].emitter);
      if(c.read_audio(src,a)!=Result::success) return;
      if(tick==1 && a.playing && a.gain>.8f && c.read_entity(src,source)==Result::success && c.read_entity(r::id(2),car)==Result::success &&
         std::abs(car.position[0]-source.position[0])<.0001 && std::abs(car.position[1]-source.position[1])<.0001 && std::abs(car.position[2]-source.position[2])<.0001)
          std::fputs("CABIN_RADIO_ON\\n",stderr);
      if(tick==2 && !a.playing) std::fputs("CABIN_RADIO_OFF\\n",stderr);
      if(tick==3) {key(c,Key::tab,true);if(passthrough==1 && updates==3)std::fputs("BASE_PASSTHROUGH\\n",stderr);}
    }
    void on_stop(Context &c) override {game.on_stop(c);}
};
VICE_GAME_MODULE(Test)
''')
        run('world','validate',dst/radio.WORLD)
        built,_=run('project','build',dst/'cabin.viceproj')
        state,stderr=run('runtime','simulate',built['game_executable'],4,dst/'out.vworldc')
        for marker in ('CABIN_RADIO_ON','CABIN_RADIO_OFF','BASE_PASSTHROUGH'):
            if marker not in stderr: raise AssertionError(f'{marker} absent; {state=} {stderr=}')
        assert state['physics'] is True and state['entities']==8
        print('PASS: original catalog cooked, production radio adapter mounted an abstract seat, selected Drift, played/moved with carrier, turned off, forwarded base callbacks, checkpointed.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--vice',type=Path,required=True)
    check(p.parse_args().vice.resolve())
