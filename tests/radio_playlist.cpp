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
unsigned active_cue=0;
std::uint64_t seeded_phase=0;
bool output_controlled=false, duplicate_cue_stopped=false;

template<class C,class Api=HostApi>
void verify_broadcast(){
  // Older SDKs must compile and run this same translation unit.
  if constexpr(requires(Api &a){a.bind_audio_program;a.read_audio_program;}){
    using Program=typename C::AudioProgramSnapshot;
    for(auto &s:states)s=AudioSnapshot{};
    states[2].playing=true;states[2].gain=.8F; // migration from a legacy two-song save
    Api api;
    api.read_audio=[](void*,EntityId e,AudioSnapshot* out) noexcept{
      const int i=lookup(e);
      if(i==1||i<0)return Result::not_found; // a split cue is absent in this checkpoint
      *out=states[i];return Result::success;
    };
    api.bind_audio_program=[](void*,EntityId output,const EntityId* cues,std::uint32_t count,std::uint64_t phase) noexcept{
      assert(lookup(output)==0&&count==2&&lookup(cues[0])==0&&lookup(cues[1])==2);
      seeded_phase=phase;states[0].playing=true;return Result::success;
    };
    api.read_audio_program=[](void*,EntityId e,Program* out) noexcept{
      assert(lookup(e)==0);
      out->cue_index=active_cue;out->cue_count=2;return Result::success;
    };
    api.control_audio=[](void*,EntityId e,float g,float pitch,std::uint32_t play,std::uint32_t reset) noexcept{
      int i=lookup(e);assert(i==0||i==2);assert(!reset&&pitch==1.F);
      if(i==0){assert(play);output_controlled=true;} // gain-only, even as it reaches zero
      if(i==2){assert(!play&&g==0);duplicate_cue_stopped=true;}
      states[i].playing=play;states[i].gain=g;return Result::success;
    };
    C c(&api);ArcadeAudio radio;radio.initialize(c,id(1));
    assert(seeded_phase==17*48'000&&duplicate_cue_stopped);
    assert(radio.tuned()==1&&std::string_view(radio.track()->title)=="Rain on Biscayne");
    radio.select(-1);assert(!radio.track());
    // The host mixer advances while muted. On a cold tune, the game must
    // request live metadata and map the compact cue index past the missing part.
    active_cue=1;radio.select(1);radio.refresh_program(c);
    assert(std::string_view(radio.track()->title)=="Second title");
    assert(std::string_view(radio.track()->artist)=="Actual artist");
    EntitySnapshot car{};car.rotation[3]=1;CharacterSnapshot motion{};
    radio.update(c,id(1),car,motion,true,.016F);assert(output_controlled&&states[0].gain>0);
    radio.select(-1);
    for(int i=0;i<140;++i)radio.update(c,id(1),car,motion,true,.016F);
    assert(states[0].playing&&states[0].gain==0.F&&!states[2].playing);
    active_cue=0;radio.select(1);radio.refresh_program(c);
    assert(std::string_view(radio.track()->title)=="Rain on Biscayne");
    assert(std::string_view(radio.track()->artist)=="Alba");
  }
}
}
int main(){verify_playlist();verify_broadcast<Context>();}
