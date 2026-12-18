#include <cassert>
#include <string_view>
#include "../game/game.cpp"
namespace {
using namespace crashout_radio_native;
AudioSnapshot speakers[4];
bool seat=true;
bool is_player(EntityId e){return same_entity(e,id(1));}
int number(EntityId e){for(int i=0;i<4;++i)if(same_entity(e,id(8420+i)))return i;return -1;}
void focus_request_test(){
  struct Legacy {unsigned size=sizeof(Legacy); float untouched=18;};
  struct Capable {
    unsigned size=sizeof(Capable),offline_focus_available=0,offline_focus_held=0;
    float background_blur_pixels=0;
  };
  Legacy legacy;
  crashout_radio::request_focus(legacy,true);assert(legacy.untouched==18);
  Capable frame;
  crashout_radio::request_focus(frame,true);assert(!frame.offline_focus_held&&!frame.background_blur_pixels);
  frame.offline_focus_available=1;
  crashout_radio::request_focus(frame,true);assert(frame.offline_focus_held&&frame.background_blur_pixels>3);
  crashout_radio::request_focus(frame,false);assert(!frame.offline_focus_held&&!frame.background_blur_pixels);
  frame.offline_focus_available=2;
  crashout_radio::request_focus(frame,true);assert(!frame.offline_focus_held&&!frame.background_blur_pixels);
  frame.size=offsetof(Capable,background_blur_pixels);frame.background_blur_pixels=5;
  frame.offline_focus_available=1;
  crashout_radio::request_focus(frame,true);assert(!frame.offline_focus_held&&frame.background_blur_pixels==5);
}
void controls_test(){
  HostApi h;
  h.read_character_attachment=[](void*, EntityId e,CharacterAttachmentSnapshot* snap) noexcept {
    if(!is_player(e))return Result::not_found;snap->attached=seat;return Result::success;
  };
  h.read_audio=[](void*,EntityId e,AudioSnapshot* snap) noexcept{
    if(is_player(e))return Result::success;int i=number(e);if(i<0)return Result::not_found;*snap=speakers[i];return Result::success;
  };
  Context c(&h); ArcadeAudio a; a.initialize(c,id(1));RadioControls w;
  auto frame=[&](bool hold,float x,float y,bool cancel=false,bool off=false,bool connected=true){
    Pad p{}; p.connected=connected;p.hold=hold;p.x=x;p.y=y;p.cancel=cancel;p.off=off;w.poll(p,seat,a);
  };
  auto key=[&](Key k,bool down){Event e;e.kind=EventKind::key;e.code=static_cast<unsigned>(k);e.flags=down;w.event(c,e,a);};
  auto v=[&]{return w.view(a);};
  assert(v().tuned==-1&&!v().visible);frame(false,0,0);frame(true,0,1);
  assert(v().visible&&v().hover==0&&v().tuned==-1&&v().title[0]=='\0');
  frame(true,0.01f,0);assert(v().hover==0);
  frame(true,0.72f,0.72f);assert(v().hover==0&&!v().slots[1].available);
  frame(true,1,0);assert(v().hover==2);frame(false,0,0);
  assert(!v().visible&&v().tuned==2&&std::string_view(v().title)=="Paper Parasol"&&std::string_view(v().artist)=="CRASHOUT Original Score");
  frame(true,-1,0);frame(true,-.72f,.72f);frame(false,0,0);assert(v().tuned==2);
  frame(true,0,-1);assert(v().hover==4&&v().tuned==2);frame(true,0,-1,true);frame(false,0,0);assert(v().tuned==2);
  frame(true,-1,0);frame(false,0,0,false,false,false);assert(!v().visible&&v().tuned==2);
  frame(true,1,0);assert(!v().visible);frame(false,0,0);frame(true,0,0,false,true);frame(false,0,0);assert(v().tuned==-1);
  key(Key::t,true);key(Key::right,true);key(Key::right,false);assert(v().hover==0);key(Key::right,true);key(Key::right,false);key(Key::t,false);assert(v().tuned==2);
  key(Key::t,true);key(Key::left,true);key(Key::left,false);key(Key::escape,true);key(Key::t,false);assert(v().tuned==2);
  frame(true,0,-1);Event focus;focus.kind=EventKind::window_focus_changed;focus.flags=0;w.event(c,focus,a);frame(false,0,0);
  assert(!v().visible&&v().tuned==2);focus.flags=1;w.event(c,focus,a);
  key(Key::t,true);seat=false;frame(false,0,0);key(Key::t,false);assert(!v().visible&&v().tuned==2);
  key(Key::t,true);assert(!v().visible);seat=true;key(Key::t,true);key(Key::digit_0,true);key(Key::t,false);assert(v().tuned==-1);
}
}
int main(){controls_test();focus_request_test();}
