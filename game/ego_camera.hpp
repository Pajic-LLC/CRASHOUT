// Gameplay first-person presentation. Only the active camera, its lens and the
// local avatar facing are affected. No render-layer override or mesh edits.
#pragma once
#include <vice/runtime/module_api.hpp>
#include <algorithm>
#include <array>
#include <cmath>
namespace crashout_gamepad {
using namespace vice::runtime::module;
class EgoCamera {
 static constexpr float pi=3.14159265358979323846f;
 static float wrap(float a){return std::remainder(a,2*pi);}
 static float damp(float dt,float rate){return -std::expm1(-std::max(0.f,dt)*rate);}
 static Vector3 rotated(const float*q,Vector3 v){
   const Vector3 k{2.f*(q[1]*v.z-q[2]*v.y),2.f*(q[2]*v.x-q[0]*v.z),2.f*(q[0]*v.y-q[1]*v.x)};
   return {v.x+q[3]*k.x+q[1]*k.z-q[2]*k.y,v.y+q[3]*k.y+q[2]*k.x-q[0]*k.z,v.z+q[3]*k.z+q[0]*k.y-q[1]*k.x};
 }
 public:
 unsigned mode=0; // Stock default, farther, closer, first-person.
 float yaw=0,pitch=0,look=0,quiet=0;
 bool stock_lens=false;
 CameraLens lens{};
 bool active()const{return mode==3;}
 void initialize(float heading){yaw=heading;look=pitch=quiet=0;}
 // The bundled M3 uses the +.30 m asymmetric attachment offset. Its windshield
 // is opaque in the legacy asset, so use the driver-side bonnet optically ahead
 // of glass until an explicit separately verified cockpit asset is installed.
 static Vector3 vehicle_eye(const CharacterAttachmentSnapshot &seat,bool cockpit){
   const bool m3=seat.offset.x>.15f;
   if(m3&&cockpit)return {seat.offset.x,.385f,.12f};
   if(m3)return {seat.offset.x,.56f,.79f};
   return {seat.offset.x,.74f,.81f};
 }
 // An opt-in BMW-only asset stage may provide exactly these six independent
 // glTF cabin panes. Require the complete set before moving anything or using
 // the interior eye. Lamp lenses remain attached to their original body mesh.
 using PaneIds=std::array<EntityId,6>;
 static bool follow_glass(Context& c,const EntitySnapshot& car,const PaneIds& ids){
   static constexpr std::array<Vector3,6> local{{
     { .000000505f,.326445248f, .648304045f}, { .000000505f,.396880301f,-1.403694406f},
     {-.650554910f,.333031264f, .010164817f}, { .650554881f,.333031264f, .010163837f},
     {-.655370225f,.343834184f,-.846152973f}, { .655370700f,.343834719f,-.846152439f}
   }};
   std::array<EntitySnapshot,6> current{};
   for(unsigned i=0;i<local.size();++i){
     if(c.read_entity(ids[i],current[i])!=Result::success||current[i].region!=car.region||
        !(current[i].flags&1)||(current[i].flags&6)||current[i].motion!=Motion::static_body)return false;
   }
   std::array<RenderMeshPose,6> target{};
   std::array<bool,6> changed{};
   for(unsigned i=0;i<local.size();++i){
     const auto move=rotated(car.rotation,local[i]);auto& p=target[i];
     p.position[0]=car.position[0]+move.x;p.position[1]=car.position[1]+move.y;p.position[2]=car.position[2]+move.z;
     std::copy_n(car.rotation,4,p.rotation);
     const auto& old=current[i];
     double d=std::hypot(old.position[0]-p.position[0],old.position[1]-p.position[1],old.position[2]-p.position[2]);
     float angle=0.f;for(unsigned j=0;j<4;++j)angle+=old.rotation[j]*p.rotation[j];
     if(!std::isfinite(d)||!std::isfinite(angle))return false;
     changed[i]=d>.00002||std::abs(angle)<.999999f;
   }
   for(unsigned i=0;i<local.size();++i){
     if(!changed[i])continue;
     if(c.set_render_mesh_pose(ids[i],target[i])!=Result::success){
       // This host's setters normally finish during one writable callback.
       // If one update is rejected, restore earlier writes before the driver
       // view falls back to the bonnet. Never publish a partial cockpit.
       for(unsigned j=i;j-->0;)if(changed[j]){
         RenderMeshPose old{};
         std::copy_n(current[j].position,3,old.position);
         std::copy_n(current[j].rotation,4,old.rotation);
         (void)c.set_render_mesh_pose(ids[j],old);
       }
       return false;
     }
   }
   return true;
 }
 void aim(float dyaw,float dpitch,bool seated){
   quiet=0;
   if(seated){look=std::clamp(look+dyaw,-1.12f,1.12f);pitch=std::clamp(pitch+dpitch,-.45f,.55f);}
   else{yaw=wrap(yaw+dyaw);pitch=std::clamp(pitch+dpitch,-1.22f,1.22f);}
 }
 void idle(float dt,bool seated,bool rear_edge,bool looking){
   if(!seated)return;
   if(rear_edge){look=std::copysign(1.12f,look==0?1.f:look);quiet=.45f;return;}
   if(looking)return;
   quiet+=dt;
   if(quiet>.56f){const float s=damp(dt,4.3f);look*=1-s;pitch*=1-s;}
 }
 void restore(Context &c,EntityId camera){
   if(stock_lens&&c.set_camera_lens(camera,lens)==Result::success)stock_lens=false;
 }
 bool apply(Context &c,EntityId camera,EntityId actor,
            const CharacterAttachmentSnapshot& seat,const EntitySnapshot* car,bool cockpit=false){
   EntitySnapshot p{};CharacterSnapshot caps{};
   if(!car&&(c.read_entity(actor,p)!=Result::success||c.read_character(actor,caps)!=Result::success))return false;
   CameraPose pose{};
   if(!stock_lens&&c.read_camera_lens(camera,lens)==Result::success)stock_lens=true;
   const float near_plane=stock_lens?std::clamp(lens.near_plane,.045f,.075f):.05f;
   float az=yaw;
   if(car){
     auto eye=vehicle_eye(seat,cockpit);
     if(cockpit&&seat.offset.x>.15f){
       // This fitted character rig uses head joint index 6. Clamp the
       // correction inside the verified cabin envelope; do not follow bob
       // or an unavailable/wrong rig's vertical and lateral head motion.
       RigNodeSnapshot head{};
       if(c.read_rig_node(actor,6,head,false)==Result::success){
         const auto axis=rotated(car->rotation,{0,0,1});
         const double x=head.position[0]-car->position[0],y=head.position[1]-car->position[1],z=head.position[2]-car->position[2];
         const double forward=x*axis.x+y*axis.y+z*axis.z;
         if(std::hypot(x,y,z)<1.35&&forward>-.6&&forward<.18)
           eye.z=std::clamp(static_cast<float>(forward)+.135f,eye.z,.215f);
       }
     }
     const auto t=rotated(car->rotation,eye);
     for(unsigned i=0;i<3;++i)pose.position[i]=car->position[i];
     pose.position[0]+=t.x;pose.position[1]+=t.y;pose.position[2]+=t.z;
     const auto q=car->rotation;
     const float h=std::atan2(2.f*(q[3]*q[1]+q[0]*q[2]),1.f-2.f*(q[1]*q[1]+q[2]*q[2]));
     az=wrap(h+look);
   } else {
     // Capsule origin is at the soles. Eye height is stable under gait (does
     // not inherit bob or animated neck roll). Forward offset keeps the local
     // head behind the near plane; move it inward when a solid wall is close.
     const float incline=std::clamp(caps.height>=1.f?.91f*caps.height:1.62f,1.43f,1.78f);
     const float fx=std::sin(az),fz=std::cos(az);
     pose.position[0]=p.position[0];pose.position[1]=p.position[1]+incline;pose.position[2]=p.position[2];
     // Resolve the eye centre and four side/vertical samples against nearby
     // solids, conservatively leaving the actual near plane inside the room.
     // The capsule remains authoritative; no camera query mutates world physics.
     struct Lane{float side,vertical;};
     static constexpr std::array<Lane,5> lanes{{{0,0},{.075f,0},{-.075f,0},{0,.045f},{0,-.045f}}};
     float clearance=.23f;
     for(auto lane:lanes){
       SolidRayQuery ray{};ray.region=p.region;ray.excluded=actor;
       ray.origin[0]=pose.position[0]+fz*lane.side;
       ray.origin[1]=pose.position[1]+lane.vertical;
       ray.origin[2]=pose.position[2]-fx*lane.side;
       ray.direction={fx,0,fz};ray.max_distance=.23f+near_plane+.005f;
       SolidRaySnapshot hit{};
       if(c.raycast_solid(ray,hit)==Result::success&&hit.hit&&std::isfinite(hit.distance))
         clearance=std::min(clearance,std::max(0.f,hit.distance-near_plane-.005f));
     }
     pose.position[0]+=fx*clearance;pose.position[2]+=fz*clearance;
     // Native renderer ABI has no camera-only avatar-part mask. Match the
     // local first-person body facing to view, with clearance, rather than
     // hiding or changing materials on every camera/ray.
     (void)c.set_character_facing(actor,{0,std::sin(az*.5f),0,std::cos(az*.5f)});
   }
   const float half=(az+pi)*.5f,hy=(pitch-(car?.075f:0.f))*.5f,sy=std::sin(half),cy=std::cos(half),sp=std::sin(hy),cp=std::cos(hy);
   pose.rotation[0]=cy*sp;pose.rotation[1]=sy*cp;pose.rotation[2]=-sy*sp;pose.rotation[3]=cy*cp;
   if(stock_lens){
     auto active_lens=lens;
     active_lens.near_plane=near_plane;
     active_lens.vertical_fov_radians=1.05f;
     (void)c.set_camera_lens(camera,active_lens);
   }
   return c.set_camera_pose(camera,pose)==Result::success;
 }
};
} // namespace crashout_gamepad
