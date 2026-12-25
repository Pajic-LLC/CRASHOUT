// Actual CRASHOUT station receiver and shared view using a generated host
// with no audio payload, music, native output or private world/model.
#include <vice/runtime/module_api.hpp>
#include <vice/runtime/radio/wheel_selection.hpp>
#include <vice/runtime/radio/wheel_view.hpp>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <cstdlib>
#include <cstdio>
#include "../game/radio_catalog.generated.hpp"
using namespace vice::runtime::module;
EntityId id(unsigned n){EntityId v{};v.bytes[0]=0xc9;v.bytes[6]=0x40;v.bytes[8]=0x80;for(unsigned i=0;i<4;++i)v.bytes[15-i]=static_cast<std::uint8_t>(n>>(8*i));return v;}
bool eq(EntityId a,EntityId b){return std::memcmp(a.bytes,b.bytes,16)==0;}
Vector3 rotate(Quaternion,Vector3 v){return v;} // neutral identity car
#include "../game/arcade_audio.hpp"
#define CHECK(x) do {if(!(x)){std::fprintf(stderr,"radio adapter check failed line %d: %s\n",__LINE__,#x);std::abort();}} while(false)
struct Host {
 HostApi api{};
 struct Out{bool bound=false,relative=false,playing=false;float gain=0;std::uint64_t frame=0;unsigned binds=0,restarts=0;};
 std::array<Out,4> out{};
 bool admit=true,move=true,accept=true;
 unsigned controls=0,moves=0;
 int slot(EntityId i){for(int n=0;n<4;++n)if(eq(i,id(8420+n)))return n;return -1;}
 Host(){
  api.context=this;
  api.read_audio=[](void*p,EntityId i,AudioSnapshot*s)noexcept{
   auto& h=*static_cast<Host*>(p);int n=h.slot(i);*s={};if(n<0)return Result::no_audio;
   s->gain=h.out[n].gain;s->playing=h.out[n].playing?1U:0U;return Result::success;};
  api.bind_audio_program=[](void*p,EntityId output,const EntityId*cues,std::uint32_t count,std::uint64_t)noexcept{
   auto& h=*static_cast<Host*>(p);int n=h.slot(output);
   if(n<0||count!=1||!eq(output,cues[0])||!h.admit)return Result::invalid_argument;
   auto& a=h.out[n];a.bound=true;a.playing=true;++a.binds;return Result::success;};
  api.set_audio_program_listener_relative=[](void*p,EntityId output,std::uint32_t flag)noexcept{
   auto& h=*static_cast<Host*>(p);int n=h.slot(output);if(n<0||!h.out[n].bound)return Result::unavailable;
   h.out[n].relative=flag!=0;return Result::success;};
  api.read_audio_program=[](void*p,EntityId output,AudioProgramSnapshot*s)noexcept{
   auto& h=*static_cast<Host*>(p);int n=h.slot(output);if(n<0||!h.out[n].bound)return Result::not_found;
   *s={};s->cue_count=1;s->cue_index=0;s->cycle_frames=480000;s->program_frame=h.out[n].frame;s->cue_frame=h.out[n].frame;return Result::success;};
  api.control_audio=[](void*p,EntityId output,float gain,float,std::uint32_t play,std::uint32_t restart)noexcept{
   auto& h=*static_cast<Host*>(p);int n=h.slot(output);if(n<0)return Result::no_audio;
   ++h.controls;if(!h.accept)return Result::blocked;auto& a=h.out[n];a.gain=gain;a.playing=play!=0;a.restarts+=restart;return Result::success;};
  api.set_render_mesh_pose=[](void*p,EntityId output,const RenderMeshPose*)noexcept{
   auto& h=*static_cast<Host*>(p);if(h.slot(output)<0)return Result::not_found;++h.moves;return h.move?Result::success:Result::blocked;};
 }
};
int main(){
 using namespace vice::runtime::radio_ui;
 Host h;Context c(&h.api);ArcadeAudio r;r.initialize(c,id(1));
 CHECK(r.admitted()&&r.tuned()==-1);
 for(unsigned n=0;n<4;++n)CHECK(h.out[n].bound&&h.out[n].playing&&h.out[n].gain==0&&h.out[n].binds==1);
 CHECK(r.available(0)&&!r.available(1)&&r.available(2)&&r.available(4)&&r.available(6)&&!r.available(7));
 Selection wheel;CHECK(wheel.begin(Owner::pad,r.tuned(),r));
 wheel.aim(1,0,r);const auto count=h.controls;
 auto v=r.view(true,wheel.preview());
 CHECK(valid(v)&&v.hover==2&&v.tuned==-1&&std::strcmp(v.title,"Paper Parasol")==0&&v.slots[2].png_bytes>0&&r.tuned()==-1&&h.controls==count);
 auto candidate=wheel.finish(Owner::pad,r);CHECK(candidate==2&&r.select(c,*candidate)&&r.tuned()==2);
 EntitySnapshot car{};car.rotation[3]=1;CharacterSnapshot motion{};
 h.out[0].frame=4000;h.out[1].frame=10000;h.out[2].frame=16000;h.out[3].frame=22000;
 r.update(c,id(1),car,motion,true,.25F);
 CHECK(h.out[1].gain>.6F&&h.out[1].relative&&h.out[0].gain==0&&h.out[0].frame==4000&&h.out[0].playing);
 CHECK(h.out[1].frame==10000&&h.out[1].restarts==0&&h.out[1].binds==1);
 CHECK(r.select(c,4)&&r.tuned()==4);r.update(c,id(1),car,motion,true,.25F);
 CHECK(h.out[1].playing&&h.out[2].playing&&h.out[2].frame==16000&&h.out[2].gain>.6F&&h.out[2].restarts==0);
 CHECK(r.select(c,-1)&&r.tuned()==-1);r.update(c,id(1),car,motion,true,.25F);
 CHECK(h.out[2].gain<.2F&&h.out[2].playing);
 CHECK(r.select(c,0));h.move=false;r.update(c,id(1),car,motion,false,.25F);
 CHECK(!h.out[0].relative&&h.out[0].gain==0&&h.out[0].playing); // no stale exterior radio position
 h.accept=false;CHECK(!r.select(c,6)&&!r.available(6)&&r.tuned()==0);
 Host absent;absent.admit=false;Context other(&absent.api);ArcadeAudio unsupported;unsupported.initialize(other,id(1));
 CHECK(!unsupported.admitted()&&!unsupported.view(true,-1).visible);
 std::puts("PASS exact actual game receiver: authored sparse stations/logos/hover metadata, accepted tune, genuine VICE program routing, untouched broadcast phases, rejected pose/mute and unavailable host");
}
