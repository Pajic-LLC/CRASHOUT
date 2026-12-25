// Actual game role adapter, using the engine-owned input snapshot and typed
// lamp driver. Generated host only; no private assets, display, or device.
#include "../game/gameplay_controls.hpp"
#include <cstdlib>
#include <cstdio>
using namespace crashout_gamepad;
#define CHECK(x) do {if(!(x)){std::fprintf(stderr,"vehicle lamp/input route check failed line %d: %s\n",__LINE__,#x);std::abort();}} while(false)
struct Receiver {
 int slot=-1;unsigned selections=0;
 bool available(int s)const noexcept{return s==0||s==2;}
 int tuned()const noexcept{return slot;}
 bool select(Context&,int s)noexcept{if(s!=-1&&!available(s))return false;slot=s;++selections;return true;}
};
struct Host {
 HostApi api{};GamepadSnapshot pad{};bool head=false,rev=false,service=false,accept=true,authored=true;
 unsigned writes=0,drives=0,reads=0;float power=0,steer=0,brake=0;
 Host(){
  api.context=this;api.read_gamepad=[](void* p,GamepadSnapshot* v) noexcept{auto& s=*static_cast<Host*>(p);++s.reads;*v=s.pad;return Result::success;};
  api.control_vehicle=[](void* p,EntityId,float t,float s,float b) noexcept{auto& h=*static_cast<Host*>(p);++h.drives;h.power=t;h.steer=s;h.brake=b;return h.accept?Result::success:Result::blocked;};
  api.read_component_schema=[](void*,EntityId type,ComponentSchema* s) noexcept{
    *s={};s->type=type;s->field_count=3;std::strcpy(s->name,"Vehicle lamp state");const char* names[]={"headlamps","reverse_gear","service_brake"};
    for(unsigned i=0;i<3;i++){s->fields[i].id=i+1;s->fields[i].kind=ComponentKind::boolean;std::strcpy(s->fields[i].name,names[i]);}return Result::success;};
  api.read_component=[](void* p,EntityId owner,EntityId type,ComponentData* row) noexcept{
    auto& s=*static_cast<Host*>(p);if(!s.authored||!same(owner,ent(2)))return Result::no_component;
    *row={};row->type=type;row->field_count=3;
    for(unsigned i=0;i<3;i++){row->fields[i].id=i+1;row->fields[i].kind=ComponentKind::boolean;}
    row->fields[0].boolean=s.head;row->fields[1].boolean=s.rev;row->fields[2].boolean=s.service;return Result::success;};
  api.set_component=[](void* p,EntityId owner,const ComponentData* row) noexcept{
    auto& s=*static_cast<Host*>(p);if(!s.authored||!same(owner,ent(2)))return Result::no_component;
    ++s.writes;s.head=row->fields[0].boolean;s.rev=row->fields[1].boolean;s.service=row->fields[2].boolean;return Result::success;};
 }
};
constexpr auto bit(GamepadButton b){return gamepad_mask(b);}
int main(){
 Host h;Context context(&h.api);Controller c;Receiver r;
 EntitySnapshot body{};body.flags=1;body.region=1;body.id=ent(2);body.rotation[3]=1;
 VehicleSnapshot v{};
 c.set_seated(context,ent(2),true);
 auto key=[&](Key k,bool down,bool repeat=false){Event e{};e.kind=EventKind::key;e.code=unsigned(k);e.flags=(down?1U:0U)|(repeat?2U:0U);return c.event(context,e,true,ent(1));};
 auto sample=[&](std::uint64_t seq,std::uint32_t buttons=0,std::uint32_t pressed=0,std::uint32_t released=0,float lx=0,float ly=0,float rx=0,float ry=0,float lt=0,float rt=0){
    h.pad={};h.pad.connected=h.pad.focused=h.pad.armed=1;h.pad.sequence=seq;h.pad.buttons=buttons;h.pad.pressed=pressed;h.pad.released=released;h.pad.left_x=lx;h.pad.left_y=ly;h.pad.right_x=rx;h.pad.right_y=ry;h.pad.left_trigger=lt;h.pad.right_trigger=rt;
    return c.sample(context,true,r);
 };
 auto drive=[&]{return c.drive(context,ent(2),v,body,.25F);};
 key(Key::l,true);(void)c.sample(context,true,r);CHECK(drive()==Result::success&&h.head&&h.writes==1);key(Key::l,false);
 auto lights=bit(GamepadButton::dpad_up),hold=bit(GamepadButton::dpad_left),north=bit(GamepadButton::face_north);
 sample(1);sample(2,lights,lights);drive();CHECK(!h.head);
 const auto writes=h.writes;sample(2,lights,lights);drive();CHECK(h.writes==writes&&!h.head); // duplicate sequence cannot toggle
 sample(3);sample(4,hold,hold,0,0,0,1,0);
 CHECK(c.radio_active()&&c.radio_preview()==2&&r.selections==0); // hover never tunes
 CHECK(!sample(5,hold|lights|north,lights|north).mount);drive();CHECK(!h.head);
 c.note_radio_presentation(true); // generated explicit successful presentation marker, not real native UI
 auto release=sample(6,0,0,hold|lights|north);CHECK(!release.mount&&r.slot==2&&r.selections==1&&!c.radio_active());
 sample(7);const auto read_count=h.reads;
 v.forward_speed=6;drive();CHECK(!h.service&&h.reads==read_count); // no hidden pad poll in physics callback
 key(Key::space,true);drive();CHECK(!h.service&&h.brake>.5F);key(Key::space,false);
 sample(8,0,0,0,0,0,0,0,1,0);drive();CHECK(h.service&&!h.rev);
 v.forward_speed=0;sample(9,0,0,0,0,0,0,0,1,0);drive();CHECK(h.rev&&!h.service);
 sample(10);drive();CHECK(h.rev&&!h.service);
 key(Key::l,true);h.accept=false;CHECK(drive()==Result::blocked&&!h.head);key(Key::l,false);h.accept=true;drive();CHECK(!h.head);
 key(Key::l,true);body.linear_velocity.x=std::numeric_limits<float>::quiet_NaN();CHECK(drive()==Result::invalid_argument);key(Key::l,false);body.linear_velocity.x=0;drive();CHECK(!h.head);
 c.set_seated(context,ent(2),false);CHECK(!h.rev&&!h.service&&!h.head); // actual seat exit clears signals
 c.set_seated(context,ent(2),true);h.authored=false;const auto count=h.writes;key(Key::l,true);drive();CHECK(h.writes==count);key(Key::l,false);
 c.set_seated(context,ent(2),false);sample(11);auto onfoot=sample(12,north,north);CHECK(onfoot.mount);
 CHECK(!sample(12,north,north).mount); // no fabricated Y from a render/duplicate read
 sample(13);const auto east=bit(GamepadButton::face_east),west=bit(GamepadButton::face_west);
 CHECK(!sample(14,east,east).jump);sample(15,0,0,east);
 CHECK(sample(16,west,west).jump); // original X jump, B is only radio cancel
 sample(18,0,0,west,1,1);CHECK(c.movement().x==0&&c.movement().y==0);
 sample(19,0,0,0,1,1);CHECK(c.movement().x==0&&c.movement().y==0);
 sample(20);sample(21,0,0,0,1,1);CHECK(c.movement().x!=0&&c.movement().y!=0);
 sample(21,0,0,0,1,1);CHECK(c.movement().x==0&&c.movement().y==0);
 sample(10);CHECK(!sample(11,west,west).jump);CHECK(!sample(12,0,0,west).jump);
 CHECK(!sample(22,west,west).jump);sample(23,0,0,west);
 CHECK(!sample(24,west,west).jump);sample(25);CHECK(sample(26,west,west).jump);

 Event focus{};focus.kind=EventKind::window_focus_changed;focus.flags=0;c.event(context,focus,false,ent(1));
 CHECK(!sample(27,north,north).mount&&!c.focused());
 // Independent actual adapter opening without one presented frame never
 // tunes even with a real authoritative release on a subsequent update.
 Host hidden_host;Context hidden_context(&hidden_host.api);Controller hidden;Receiver hidden_receiver;
 hidden.set_seated(hidden_context,ent(2),true);
 auto hidden_step=[&](std::uint64_t seq,std::uint32_t b=0,std::uint32_t down=0,std::uint32_t up=0){
   auto& p=hidden_host.pad;p={};p.connected=p.focused=p.armed=1;p.sequence=seq;p.buttons=b;p.pressed=down;p.released=up;p.right_x=b?1.F:0.F;
   return hidden.sample(hidden_context,true,hidden_receiver);
 };
 hidden_step(1);hidden_step(2,hold,hold);CHECK(hidden.radio_active());
 hidden_step(3,0,0,hold);CHECK(!hidden.radio_active()&&hidden_receiver.selections==0);
 hidden_step(4,hold,hold);hidden.note_radio_presentation(true);hidden_step(5,0,0,hold);
 CHECK(hidden_receiver.selections==1&&hidden_receiver.slot==2);
 hidden_step(6,hold,hold);hidden_step(7,0,0,hold);
 CHECK(hidden_receiver.selections==1); // previous opening's marker cannot leak
 std::puts("PASS real shared adapter: accepted vehicle lamps, keyboard, authoritative D-pad/Y, radio preview/release, coast/handbrake/reverse, invalid telemetry, denied writes, seat exit and focus");
}
