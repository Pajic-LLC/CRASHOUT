// CRASHOUT-only authored vehicle/rig bindings. Shared SDK computes the view.
#pragma once
#include <vice/runtime/standard_gameplay_camera.hpp>
#include <algorithm>
#include <array>
#include <cmath>
namespace crashout_gamepad {
using namespace vice::runtime::module;
 // The bundled M3 uses the +.30 m asymmetric attachment offset. Its windshield
 // is opaque in the legacy asset, so use the driver-side bonnet optically ahead
 // of glass until an explicit separately verified cockpit asset is installed.
 inline Vector3 vehicle_eye(const CharacterAttachmentSnapshot &seat,bool cockpit){
   const bool m3=seat.offset.x>.15f;
   if(m3&&cockpit)return {seat.offset.x,.385f,.12f};
   if(m3)return {seat.offset.x,.56f,.79f};
   return {seat.offset.x,.74f,.81f};
 }
 // An opt-in BMW-only asset stage may provide exactly these six independent
 // glTF cabin panes. Require the complete set before moving anything or using
 // the interior eye. Lamp lenses remain attached to their original body mesh.
 using PaneIds=std::array<EntityId,6>;
 inline bool follow_glass(Context& c,const EntitySnapshot& car,const PaneIds& ids){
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
     const auto move=gameplay::rotate_vector(car.rotation,local[i]);auto& p=target[i];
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

inline gameplay::FirstPersonAnchors view_anchors(Context& c,EntityId actor,const CharacterSnapshot& caps,
    const CharacterAttachmentSnapshot& seat,const EntitySnapshot* car,bool cockpit){
    gameplay::FirstPersonAnchors anchors{};
    anchors.actor_eye_height=std::clamp(caps.height>=1.F?.91F*caps.height:1.62F,1.43F,1.78F);
    if(!car)return anchors;
    anchors.cabin_eye=vehicle_eye(seat,cockpit);
    if(cockpit&&seat.offset.x>.15F){
        RigNodeSnapshot head{};
        if(c.read_rig_node(actor,6,head,false)==Result::success){
            const auto axis=gameplay::rotate_vector(car->rotation,{0,0,1});
            const double x=head.position[0]-car->position[0],y=head.position[1]-car->position[1],z=head.position[2]-car->position[2];
            const double forward=x*axis.x+y*axis.y+z*axis.z;
            if(std::hypot(x,y,z)<1.35&&forward>-.6&&forward<.18)
                anchors.cabin_eye.z=std::clamp(static_cast<float>(forward)+.135F,anchors.cabin_eye.z,.215F);
        }
    }
    return anchors;
}
} // namespace crashout_gamepad
