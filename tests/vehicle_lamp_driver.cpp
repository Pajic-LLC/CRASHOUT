// The real input router and drive callback. Zero private assets or backend required.
#include "../game/gameplay_controls.hpp"
#include <cstdlib>
#include <cstdio>
using namespace crashout_gamepad;
#define CHECK(x) do {if(!(x)){std::fprintf(stderr,"vehicle lamp route check failed at line %d: %s\n",__LINE__,#x);std::abort();}} while(false)
#ifdef VICE_GAME_SDK_VEHICLE_LAMP_DRIVER_V1
struct Host {
 HostApi api{};bool head=false,rev=false,service=false,vehicle_valid=true,accept=true,authored=true;
 unsigned writes=0;float speed=0;
 Host(){
  api.context=this;api.read_vehicle=[](void* p,EntityId,VehicleSnapshot* v) noexcept{
    auto& s=*static_cast<Host*>(p);*v={};v->forward_speed=s.speed;return s.vehicle_valid?Result::success:Result::no_vehicle;};
  api.control_vehicle=[](void* p,EntityId,float,float,float) noexcept{return static_cast<Host*>(p)->accept?Result::success:Result::blocked;};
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
int main(){
 Host h;Controller c;c.native=&h.api;c.seated=true;c.dt=.25f;Controller::active=&c;
 c.base.event=[](void*,const HostApi*,const Event*) noexcept{};
 Pad pad{};auto key=[&](bool down){Event e{};e.kind=EventKind::key;e.code=unsigned(Key::l);e.flags=down?1:0;c.event(&h.api,e);};
 auto update=[&](float power=0,float brake=0){return Controller::vehicle(&h,ent(2),power,0,brake);};
 key(true);c.sample(&h.api,pad);CHECK(update()==Result::success&&h.head&&h.writes==1);key(false);
 pad.connected=true;c.sample(&h.api,pad);pad.lights=true;c.sample(&h.api,pad);update();CHECK(!h.head);c.sample(&h.api,pad);update();CHECK(!h.head);
 pad.lights=false;pad.hold=true;c.sample(&h.api,pad);pad.lights=true;c.sample(&h.api,pad);update();CHECK(!h.head);
 pad.hold=pad.lights=false;c.sample(&h.api,pad);c.sample(&h.api,pad);
 h.speed=6;update();CHECK(!h.service);update(0,1);CHECK(!h.service);update(-1);CHECK(h.service&&!h.rev);
 h.speed=0;update(-1);CHECK(h.rev&&!h.service);update();CHECK(h.rev&&!h.service);
 h.accept=false;key(true);CHECK(update()==Result::blocked&&!h.head);key(false);h.accept=true;update();CHECK(!h.head);
 key(true);h.vehicle_valid=false;update();key(false);h.vehicle_valid=true;update();CHECK(!h.head);
 c.lamps.forget();h.authored=false;auto count=h.writes;key(true);update();CHECK(h.writes==count);key(false);
 Controller::active=nullptr;std::puts("passed: active driver lights callback, keyboard-only, D-pad, wheel, coast, handbrake, brake vs reverse, rejected commands, unauthored vehicle");
}
#else
int main(){ std::puts("vehicle lighting capability absent in this SDK; no activation tested"); return 77; }
#endif
