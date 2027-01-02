// Noncombat controls shared by the current CRASHOUT module and legacy packaged entry point.
// Preserve original character/vehicle rules, camera collision solver, gamepad radio and saves.
#pragma once
#include <vice/runtime/module_api.hpp>
#include <algorithm>
#include <cmath>
#include <cstring>
#include <new>
#include "radio_pad.hpp"
#include "driving_dynamics.hpp"
#if defined(CRASHOUT_REQUIRE_VEHICLE_LAMPS) && !defined(VICE_GAME_SDK_VEHICLE_LAMP_DRIVER_V1)
#error "This vehicle lighting playtest requires the reviewed VICE vehicle lamp SDK."
#endif
#include "on_foot_follow.hpp"
#include "ego_camera.hpp"
namespace crashout_gamepad {
using namespace vice::runtime::module;
using Pad=crashout_radio_native::Pad;
constexpr float pi=3.14159265359f;
inline float wrap_angle(float angle){return std::remainder(angle,2*pi);}
inline EntityId ent(unsigned n){EntityId i{};i.bytes[0]=0xc9;i.bytes[6]=0x40;i.bytes[8]=0x80;for(int j=0;j<4;++j)i.bytes[15-j]=static_cast<unsigned char>(n>>(8*j));return i;}
inline bool same(EntityId a,EntityId b){return std::memcmp(a.bytes,b.bytes,16)==0;}
inline float heading(const EntitySnapshot &e){auto q=e.rotation;return std::atan2(2.f*(q[3]*q[1]+q[0]*q[2]),1.f-2.f*(q[1]*q[1]+q[2]*q[2]));}
inline float trigger(float x){return std::clamp((x-.045f)/.955f,0.f,1.f);}
struct Stick{float x,y;};
inline Stick stick(float x,float y,float dead=.16f){
 const float l=std::hypot(x,y);if(!(l>dead))return {};
 const float f=std::min(1.f,(l-dead)/(1.f-dead))/l;
 return {x*f,y*f};
}
struct Controller {
#ifdef CRASHOUT_M3_WHEELS
 float roll[4]{};
 void wheels(Context &c,const EntitySnapshot &car) {
   VehicleSnapshot vehicle{};
   if(c.read_vehicle(ent(2),vehicle)!=Result::success)return;
   const auto *q=car.rotation;
   // Use the actual contact order and steering limit of the staged carrier.
   for(int i=0;i<4;++i){
     const auto &tire=vehicle.wheels[i];
     if(tire.grounded)
       roll[i]=std::remainder(roll[i]+dt*vehicle.forward_speed/.326894f,2*pi);
     float y=tire.grounded?std::clamp(-tire.suspension_length+.006894f,-.46f,-.30f):-.393106f;
     const auto pivot=EgoCamera::rotated(q,{i%2?.78863f:-.78863f,y,i<2?1.494799f:-1.235527f});
     const float steer=i<2?vehicle.steering*.25f:0.f;
     float s=std::sin(steer),t=std::cos(steer);
     for(int j=0;j<2;++j){
       // The caliper steers with the axle but never spins with the disc.
       float a=j?0.f:std::sin(roll[i]*.5f),b=j?1.f:std::cos(roll[i]*.5f);
       float x=t*a,yaw=s*b,z=-s*a,w=t*b;
       RenderMeshPose p{};
       p.position[0]=car.position[0]+pivot.x;
       p.position[1]=car.position[1]+pivot.y;
       p.position[2]=car.position[2]+pivot.z;
       p.rotation[0]=q[3]*x+q[0]*w+q[1]*z-q[2]*yaw;
       p.rotation[1]=q[3]*yaw-q[0]*z+q[1]*w+q[2]*x;
       p.rotation[2]=q[3]*z+q[0]*yaw-q[1]*x+q[2]*w;
       p.rotation[3]=q[3]*w-q[0]*x-q[1]*yaw-q[2]*z;
       (void)c.set_render_mesh_pose(ent(8800+2*i+j),p);
     }
   }
 }
#endif
#ifdef CRASHOUT_BCC_FLIGHTS
 struct Bank {float x,y,low,high,dir,gap;};
 static constexpr Bank banks[]={BCC_BANKS};
 static constexpr float belt=.52f;
 double cycle_position=0;

 void flights(Context &c) {
   // Each periodic mesh moves as one unit. Rebase once per tread under the combs.
   cycle_position=std::remainder(cycle_position+dt*belt/BCC_PITCH,1.);
   unsigned lane=0;
   for(const auto &b:banks)for(int sign:{1,-1}){
     RenderMeshPose pose{};
     pose.position[0]=b.dir*sign*cycle_position*BCC_PITCH;
     pose.position[1]=sign*cycle_position*(b.high-b.low)/BCC_COUNT;
     (void)c.set_render_mesh_pose(ent(BCC_ID+lane++),pose);
   }
 }
 static void ride(Context &c,EntityId id,Vector3 &delta) {
   CharacterSnapshot actor{};
   if(c.read_character(id,actor)!=Result::success||actor.ground_state!=CharacterGroundState::grounded)return;
   for(const auto &b:banks){
     double u=(actor.position[0]-b.x)*b.dir, v=-actor.position[2]-b.y;
     constexpr double run=BCC_COUNT*BCC_PITCH;
     if(u<-.36||u>run+.12||std::abs(std::abs(v)-b.gap)>.71)continue;
     double floor=b.low+std::clamp((u+BCC_PITCH*.5)/run,0.,1.)*(b.high-b.low);
     if(std::abs(actor.position[1]-floor)>.36)continue;
     // Set a belt velocity while idle. Never feed last frame's speed back as acceleration.
     delta.x=belt*b.dir*(v<0?1:-1);
     return;
   }
 }
#endif
 ModuleApi base{};Pad pad{},last{}; bool focused=true,ready=false,seated=false,has_yaw=false,mouse=false,keyboard_wheel=false,ignore_look=false,jump=false;
 bool demo=false,previous_seat=false;
 float desired_yaw=0,desired_pitch=-.094f,quiet=0,dt=0;
 crashout_drive::Handling handling;
#if defined(VICE_GAME_SDK_VEHICLE_LAMP_DRIVER_V1)
 VehicleLampDriver lamps;
#endif
 bool lamp_pad_edge=false,lamp_key_edge=false,lamp_key_held=false;
 void clear_lamp_edges() noexcept {lamp_pad_edge=lamp_key_edge=false;}
 FootFollow foot;
 EgoCamera ego;
 const HostApi *native=nullptr;
 static inline thread_local Controller* active=nullptr;
 void dispatch(const HostApi*h,const Event&e){base.event(base.state,h,&e);}
 void mousebutton(const HostApi*h,bool down){Event e{};e.kind=EventKind::mouse_button;e.code=1;e.flags=down?1:0;dispatch(h,e);}
 void orbit(const HostApi*h,float yaw,float pitch){
   if(std::abs(yaw)+std::abs(pitch)<1e-7f)return;
   const float newpitch=std::clamp(desired_pitch+pitch,-.48f,.12f);
   Event e{};e.kind=EventKind::mouse_move;e.delta_x=yaw/.003f;e.delta_y=(newpitch-desired_pitch)/.002f;
   if(!mouse)mousebutton(h,true);dispatch(h,e);if(!mouse)mousebutton(h,false);
   desired_yaw=wrap_angle(desired_yaw+yaw);desired_pitch=newpitch;
 }
 void key(const HostApi*h,Key k){Event e{};e.kind=EventKind::key;e.code=static_cast<unsigned>(k);e.flags=1;dispatch(h,e);e.flags=0;dispatch(h,e);}
 // The native render-frame callback is read-only. Poll there, but deliver
 // discrete gameplay actions exactly once from the next writable sim tick.
 // Keep separate taps in order even if several render frames precede a tick.
 Key pending_keys[8]{}; unsigned pending_count=0;
 void queue_key(Key k){if(pending_count<8)pending_keys[pending_count++]=k;}
 void dispatch_pending(const HostApi*h){
   const unsigned n=pending_count;pending_count=0;
   for(unsigned i=0;i<n;++i){
     if(pending_keys[i]==Key::c)cycle(h);
     else key(h,pending_keys[i]);
   }
 }
 template<class Upstream>
 void frame_input(const HostApi*h,const Pad& p,Upstream&& upstream){
   crashout_radio_native::ScopedFramePad snapshot(p);
   sample(h,p);
   upstream();
 }
 void sample(const HostApi*,Pad p){
   if(!p.connected||!focused){pending_count=0;lamp_pad_edge=false;ready=false;pad=last={};jump=false;return;}
   if(!ready){last=p;pad={};if(!p.north&&!p.off&&!p.view&&!p.action&&!p.hold&&!p.look_back&&!p.lights && trigger(p.rt)==0 && trigger(p.lt)==0 && std::hypot(p.move_x,p.move_y)<.16f)ready=true;return;}
   pad=p;
   const bool wheel=seated&&(p.hold||last.hold||keyboard_wheel);
   if(wheel){ignore_look=true;jump=false;}
   else{
     if(seated&&p.lights&&!last.lights)lamp_pad_edge=!lamp_pad_edge;
     if(p.north&&!last.north)queue_key(Key::e);
     if(p.action&&!last.action&&!seated)queue_key(Key::f);
     if(p.view&&!last.view)queue_key(Key::c);
     if(p.off&&!last.off&&!seated)jump=true;
   }
   if(ignore_look&&!wheel&&std::hypot(p.x,p.y)<.20f)ignore_look=false;
   last=p;
 }
 void cycle(const HostApi*h){
   if(keyboard_wheel||(seated&&pad.hold))return;
   foot.inspector=false;
   ego.mode=(ego.mode+1)%4;
   if(ego.active())ego.initialize(desired_yaw);
   else key(h,Key::c); // Each third-person state uses the existing zoom behavior.
   const char* label=ego.active()?"First-person camera":ego.mode==0?"Standard camera":ego.mode==1?"Wide camera":"Close camera";
   Context(h).log(LogLevel::info,label);
 }
 void event(const HostApi*h,const Event &e){
   if(focused&&e.kind==EventKind::key&&static_cast<Key>(e.code)==Key::c){
     if((e.flags&3)==1)cycle(h);
     return;
   }
   if(focused&&ego.active()&&!keyboard_wheel&&(!seated||!pad.hold)){
     if(e.kind==EventKind::mouse_move){
       ego.aim(static_cast<float>(-e.delta_x)*.003f,static_cast<float>(-e.delta_y)*.002f,seated);return;
     }
     if(e.kind==EventKind::key){
       const auto k=static_cast<Key>(e.code);
       if(k==Key::q||k==Key::r){if((e.flags&3)==1)ego.aim(k==Key::q?-.26179939f:.26179939f,0.f,seated);return;}
       if(k==Key::v||k==Key::n||k==Key::b)return;
     }
   }
   if(e.kind==EventKind::window_focus_changed){foot.unfocus();clear_lamp_edges();lamp_key_held=false;}
   if(focused&&e.kind==EventKind::key&&static_cast<Key>(e.code)==Key::l){
     bool down=(e.flags&1U)!=0;
     if(seated&&!keyboard_wheel&&!pad.hold&&down&&!lamp_key_held&&!(e.flags&2U))lamp_key_edge=!lamp_key_edge;
     lamp_key_held=down;
   }
   if(focused&&e.kind==EventKind::key){
     const auto k=static_cast<Key>(e.code);bool down=e.flags&1,edge=(e.flags&3)==1;
     constexpr std::array<Key,8> dirs={Key::w,Key::s,Key::a,Key::d,Key::up,Key::down,Key::left,Key::right};
     for(size_t i=0;i<dirs.size();++i)if(k==dirs[i])foot.keys[i]=down;
     if(k==Key::space)foot.sprint=down;
     if(edge&&k==Key::g)foot.jog=!foot.jog;
     if(edge&&(k==Key::q||k==Key::r))foot.manual();
     if(edge&&!seated&&(k==Key::v||k==Key::n))foot.inspector=!foot.inspector;
     if(edge&&k==Key::c)foot.inspector=false;
   }
   if(e.kind==EventKind::window_focus_changed){pending_count=0;focused=(e.flags&1)!=0;mouse=false;ready=false;pad=last={};keyboard_wheel=false;jump=false;handling.reset();}
   if(e.kind==EventKind::mouse_button&&e.code==1)mouse=(e.flags&1)!=0;
   if(e.kind==EventKind::key){
     auto k=static_cast<Key>(e.code);if(k==Key::t){keyboard_wheel=seated&&(e.flags&1)!=0;if(keyboard_wheel)ignore_look=true;}
     if(focused && !keyboard_wheel && !pad.hold && (e.flags&3)==1 && (k==Key::q||k==Key::r)){desired_yaw=wrap_angle(desired_yaw+(k==Key::q?-.26179939f:.26179939f));quiet=0;}
   }
   if(e.kind==EventKind::mouse_move&&focused&&mouse&&!keyboard_wheel&&!pad.hold){
     Event m=e;m.delta_x=-e.delta_x;m.delta_y=-e.delta_y;
     if(std::abs(m.delta_x)+std::abs(m.delta_y)>0){
       quiet=0;foot.manual();desired_yaw=wrap_angle(desired_yaw+static_cast<float>(m.delta_x)*.003f);
       desired_pitch=std::clamp(desired_pitch+static_cast<float>(m.delta_y)*.002f,-.48f,.12f);
     }
     dispatch(h,m);return;
   }
   dispatch(h,e);
 }
 void advance(const HostApi*h,float delta){
   native=h;dt=std::clamp(delta,0.f,.25f);Context c(h);
   // A render poll may queue Y or View just before another render poll opens
   // the radio. Withdraw those unsent game actions once the picker owns input.
   if(focused&&!(seated&&(keyboard_wheel||pad.hold)))dispatch_pending(h);
   else pending_count=0;
   CharacterAttachmentSnapshot seat{};EntitySnapshot car{},cam{};
   if(c.read_character_attachment(ent(1),seat)!=Result::success||c.read_entity(ent(4),cam)!=Result::success){clear_lamp_edges();base.update(base.state,h,delta);return;}
   const bool car_valid=c.read_entity(ent(2),car)==Result::success;
   seated=seat.attached&&same(seat.carrier,ent(2))&&car_valid;
   ComponentData session{};demo=false;
   if(c.read_component(ent(5),ent(4000),session)==Result::success)for(unsigned i=0;i<session.field_count;++i)if(session.fields[i].id==3)demo=session.fields[i].boolean!=0;
   if(demo){clear_lamp_edges();base.update(base.state,h,delta);previous_seat=seated;return;}
   const bool first_pose=!has_yaw;
   if(first_pose || seated!=previous_seat){desired_yaw=seated?heading(car):wrap_angle(heading(cam)-pi);has_yaw=true;quiet=0;handling.reset();jump=false;foot.reset();}
   const bool transition=seated!=previous_seat;
   if(transition||!focused||keyboard_wheel||pad.hold)clear_lamp_edges();
#if defined(VICE_GAME_SDK_VEHICLE_LAMP_DRIVER_V1)
   if(previous_seat&&!seated)lamps.release(c,ent(2));
#endif
   bool entered=seated&&!previous_seat;previous_seat=seated;
   if(ego.active()&&(transition||first_pose)){
     EntitySnapshot p{};
     ego.initialize(seated?heading(car):(first_pose?desired_yaw:
       (c.read_entity(ent(1),p)==Result::success?heading(p):desired_yaw)));
   }
   if(!ego.active())ego.restore(c,ent(4));
   const bool owning=seated&&(keyboard_wheel||pad.hold);
   auto move=stick(pad.move_x,pad.move_y); const bool analog=move.x||move.y;
   const float forward=analog?move.y:foot.kb_y(), strafe=analog?move.x:foot.kb_x();
   if(!seated&&focused&&!ego.active())foot.input(strafe,forward,desired_yaw,dt);
   if(ego.active()&&focused&&!owning&&!entered){
     auto look=ignore_look?Stick{}:stick(pad.x,pad.y,.16f);
     if(look.x||look.y)ego.aim(-look.x*std::abs(look.x)*3.1f*dt,look.y*std::abs(look.y)*1.62f*dt,seated);
     ego.idle(dt,seated,pad.look_back,look.x||look.y);
   }
   if(!ego.active()&&focused&&!owning&&!entered){
     auto look=ignore_look?Stick{}:stick(pad.x,pad.y,.16f);
     if(seated&&pad.look_back){orbit(h,wrap_angle(heading(car)+pi-desired_yaw)*-std::expm1(-dt*14.f),0);quiet=1.4f;}
     else if(look.x||look.y){quiet=0;foot.manual();orbit(h,-look.x*std::abs(look.x)*3.3f*dt,look.y*std::abs(look.y)*1.5f*dt);}
     else if(seated){
       quiet+=dt;
       if(quiet>.9f){
         const float speed=std::hypot(car.linear_velocity.x,car.linear_velocity.z);
         const float gain=-std::expm1(-dt*std::clamp(2.5f+speed*.08f,2.5f,4.3f));
         orbit(h,wrap_angle(heading(car)-desired_yaw)*gain,(-.094f-desired_pitch)*gain);
       }
     }
   }
   if(!ego.active()&&!seated&&focused){
     CharacterSnapshot actor{};
     if(c.read_character(ent(1),actor)==Result::success){
       const bool looking=mouse||(!ignore_look&&(stick(pad.x,pad.y).x||stick(pad.x,pad.y).y));
       const auto turn=foot.follow(desired_yaw,desired_pitch,actor.velocity.x-actor.ground_velocity.x,
         actor.velocity.z-actor.ground_velocity.z,forward,dt,looking);
       if(turn.yaw||turn.pitch)orbit(h,turn.yaw,turn.pitch);
     }
   }
   HostApi routed{};std::memcpy(&routed,h,std::min<size_t>(sizeof(routed),h->size));routed.size=std::min<std::uint32_t>(sizeof(routed),h->size);
   if(routed.control_vehicle)routed.control_vehicle=vehicle;
   if(routed.control_character)routed.control_character=character;
   Controller *old=active;active=this;base.update(base.state,&routed,delta);active=old;
   // The six IDs are only authored for the opt-in detached BMW cockpit panes.
   const bool cockpit=car_valid&&EgoCamera::follow_glass(c,car,{ent(8790),ent(8791),ent(8792),ent(8793),ent(8794),ent(8795)});
#ifdef CRASHOUT_BCC_FLIGHTS
   flights(c);
#endif
#ifdef CRASHOUT_M3_WHEELS
   if(car_valid)wheels(c,car);
#endif
   if(ego.active())(void)ego.apply(c,ent(4),ent(1),seat,seated?&car:nullptr,cockpit);
   jump=false;native=nullptr;
 }
 static Result vehicle(void*ctx,EntityId id,float throttle,float steer,float brake)noexcept{
   auto &s=*active;
   if(s.seated&&same(id,ent(2))){
     Context c(s.native);VehicleSnapshot car{}; EntitySnapshot body{};
     if(c.read_vehicle(id,car)==Result::success){
       if(c.read_entity(id,body)==Result::success){
         float h=heading(body);
         s.handling.observe(body.linear_velocity.x*std::cos(h)-body.linear_velocity.z*std::sin(h),body.angular_velocity.y);
       }
       auto st=stick(s.pad.move_x,s.pad.move_y);
       auto cmd=s.handling.update(s.dt,car.forward_speed,std::max(std::max(throttle,0.f),trigger(s.pad.rt)),
         std::max(std::max(-throttle,0.f),trigger(s.pad.lt)),std::clamp(steer+st.x,-1.f,1.f),brake>.5f||s.pad.rb);
       const auto result=s.native->control_vehicle(ctx,id,cmd.throttle,cmd.steer,cmd.brake);
#if defined(VICE_GAME_SDK_VEHICLE_LAMP_DRIVER_V1)
       if(result==Result::success) (void)s.lamps.apply(c,id,s.lamp_key_edge!=s.lamp_pad_edge,cmd.reverse_gear,cmd.service_brake);
#endif
       s.clear_lamp_edges();
       return result;
     }
   }
   if(same(id,ent(2)))s.clear_lamp_edges();
   return s.native->control_vehicle(ctx,id,throttle,steer,brake);
 }
 static Result character(void*ctx,EntityId id,Vector3 delta,float initialJump)noexcept{
   auto &s=*active;
   if(!s.seated&&same(id,ent(1))&&s.focused){
     auto v=stick(s.pad.move_x,s.pad.move_y);
     const bool analog=v.x||v.y;
     // Match the sidecar's authored walk/jog/sprint speeds and acceleration for keyboard.
     // Only override keyboard when its original camera-relative basis actually diverges.
     const bool kb=!analog&&(s.foot.kb_x()||s.foot.kb_y())&&(s.ego.active()||(s.foot.moving&&std::abs(wrap_angle(s.foot.basis-s.desired_yaw))>.0001f));
     if(kb){v={s.foot.kb_x(),s.foot.kb_y()};float n=std::max(1.f,std::hypot(v.x,v.y));v.x/=n;v.y/=n;}
     if(v.x||v.y||s.jump){
       Context c(s.native);CharacterSnapshot actor{};
       if(c.read_character(id,actor)==Result::success){
         if(v.x||v.y){
           float mag=std::min(1.f,std::hypot(v.x,v.y));
           const float speed=kb?(s.foot.sprint?4.1f:s.foot.jog?2.43f:1.28f):s.pad.south?4.1f:(1.28f+1.15f*std::clamp((mag-.62f)/.38f,0.f,1.f));
           float h=s.ego.active()?s.ego.yaw:(s.foot.moving?s.foot.basis:s.desired_yaw),wx=speed*(v.y*std::sin(h)-v.x*std::cos(h)),wz=speed*(v.y*std::cos(h)+v.x*std::sin(h));
           float vx=actor.velocity.x-actor.ground_velocity.x,vz=actor.velocity.z-actor.ground_velocity.z;
           float dx=wx-vx,dz=wz-vz,len=std::hypot(dx,dz);
           float step=len>0?std::min(1.f,(kb?(vx*wx+vz*wz<0?5.2f:3.15f):(vx*wx+vz*wz<0?7.f:5.f))*s.dt/len):0;
           delta={vx+dx*step,0,vz+dz*step};
         }
         if(s.jump&&actor.ground_state==CharacterGroundState::grounded)initialJump=4.4f;
       }
     }
   }
#ifdef CRASHOUT_BCC_FLIGHTS
   if(!s.seated&&same(id,ent(1))&&initialJump==0&&!s.foot.kb_x()&&!s.foot.kb_y()&&
      std::hypot(s.pad.move_x,s.pad.move_y)<.16f&&std::hypot(delta.x,delta.z)<.65f){
     Context c(s.native);
     ride(c,id,delta);
   }
#endif
   return s.native->control_character(ctx,id,delta,initialJump);
 }
};
inline bool wrap(ModuleApi *out)noexcept{
 auto s=new(std::nothrow) Controller{};
 if(!s){out->destroy(out->state);*out={};return false;}
 s->base=*out;out->state=s;
 out->start=[](void*r,const HostApi*h)noexcept{auto&s=*static_cast<Controller*>(r);return s.base.start(s.base.state,h);};
 out->event=[](void*r,const HostApi*h,const Event*e)noexcept{if(e)static_cast<Controller*>(r)->event(h,*e);};
 out->update=[](void*r,const HostApi*h,double dt)noexcept{static_cast<Controller*>(r)->advance(h,static_cast<float>(dt));};
 out->frame=[](void*r,const HostApi*h,Frame*f)noexcept{
   auto&s=*static_cast<Controller*>(r);
   s.frame_input(h,crashout_radio_native::poll(),[&]{s.base.frame(s.base.state,h,f);});
 };
 out->stop=[](void*r,const HostApi*h)noexcept{auto&s=*static_cast<Controller*>(r);s.base.stop(s.base.state,h);};
 out->destroy=[](void*r)noexcept{auto*s=static_cast<Controller*>(r);s->base.destroy(s->base.state);delete s;};
 return true;
}
}  // namespace crashout_gamepad
