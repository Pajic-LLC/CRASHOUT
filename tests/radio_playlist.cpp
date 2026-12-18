// This test is compiled by radio_catalog.py against its generated three-cue catalog.
#include <cassert>
#include <string_view>
#include "game.cpp"
namespace {
AudioSnapshot states[3];
int lookup(EntityId e){
  for(unsigned i=0;i<3;++i)if(same_entity(e,id(crashout_radio_catalog::tracks[i].emitter)))return i;return -1;
}
void verify_playlist(){
  HostApi api;
  api.read_audio=[](void*,EntityId e,AudioSnapshot* out) noexcept{
    int i=lookup(e);if(i<0)return Result::not_found;*out=states[i];return Result::success;
  };
  api.control_audio=[](void*,EntityId e,float g,float,std::uint32_t play,std::uint32_t reset) noexcept{
    auto& st=states[lookup(e)];st.gain=g;st.playing=play;if(reset)st.time=0;return Result::success;
  };
  Context c(&api);ArcadeAudio radio;radio.initialize(c,id(1));assert(radio.available(1));radio.select(1);
  EntitySnapshot car{};car.rotation[3]=1;CharacterSnapshot motion{};
  auto advance=[&]{radio.update(c,id(1),car,motion,true,.016F);};
  auto title=[&]{return std::string_view(radio.track()->title);};
  for(auto &state:states)state.duration=1;
  advance();assert(states[0].playing&&title()=="Rain on Biscayne");
  states[0].playing=false;states[0].time=1;advance();assert(!states[0].playing&&states[1].playing&&title()=="Rain on Biscayne");
  states[1].playing=false;states[1].time=1;advance();assert(states[2].playing&&title()=="Second title");
  states[2].playing=false;states[2].time=1;advance();assert(states[0].playing&&title()=="Rain on Biscayne");
  radio.select(-1);for(int i=0;i<100;++i)advance();for(auto& state:states)assert(!state.playing);
}
}
int main(){verify_playlist();}
