// On-foot follow assistance. Automatic camera motion must never steer the actor.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
namespace crashout_gamepad {
struct FootFollow {
  float basis=0, previous_input_angle=0, moving_time=0, look_hold=0;
  float turn_speed=0, pitch_speed=0; bool moving=false, inspector=false, jog=false;
  std::array<bool,8> keys{}; bool sprint=false;
  static constexpr float tau=6.28318530718f;
  static float shortest(float r){return std::remainder(r,tau);}
  void release(){moving=false;moving_time=0;turn_speed=pitch_speed=0;}
  void reset(){release();look_hold=.25f;inspector=false;}
  void unfocus(){reset();keys.fill(false);sprint=false;}
  void manual(){look_hold=.95f;turn_speed=pitch_speed=0;}
  float kb_x()const{return float(keys[3]||keys[7])-float(keys[2]||keys[6]);}
  float kb_y()const{return float(keys[0]||keys[4])-float(keys[1]||keys[5]);}
  void input(float x,float y,float yaw,float dt) {
    float magnitude=std::hypot(x,y);
    if(magnitude<.07f){release();basis=yaw;return;}
    float a=std::atan2(x,y);
    if(!moving){basis=yaw;moving_time=0;}
    else {
      // A held direction stays world-stable, even during a 360-degree orbit.
      // Re-steering gently reacquires screen-relative input; a reversal re-acquires fully.
      float change=std::abs(shortest(a-previous_input_angle));
      if(change>.002f)basis=shortest(basis+shortest(yaw-basis)*std::min(1.f,change*0.85f));
    }
    moving=true;previous_input_angle=a;moving_time+=dt;
  }
  struct Turn{float yaw=0,pitch=0;};
  Turn follow(float yaw,float pitch,float vx,float vz,float forward,float dt,bool looking) {
    if(looking)manual();else look_hold=std::max(0.f,look_hold-dt);
    const float speed=std::hypot(vx,vz);
    if(looking||inspector||!moving||speed<.32f||moving_time<.52f||look_hold>0||forward<-.35f){
      turn_speed=pitch_speed=0;return {};
    }
    // Unhurried when strafing; quicker when running ahead. No swing on an about-face/backpedal.
    const float pace=std::clamp((speed-.32f)/3.65f,0.f,1.f);
    const float weight=std::clamp(.38f+.62f*std::max(0.f,forward)+.17f*pace,.38f,1.f);
    const float maxrate=(1.05f+1.25f*pace)*weight;
    const float k=(1.95f+.95f*pace)*weight;
    float e=shortest(std::atan2(vx,vz)-yaw);
    if(std::abs(e)<.014f)e=0;
    // Velocity easing rather than hard ramp; additionally clamp to remaining error.
    float target=std::clamp(k*e,-maxrate,maxrate);
    turn_speed+=(target-turn_speed)*-std::expm1(-dt/.17f);
    float step=turn_speed*dt;
    step=(step*e>0)?std::copysign(std::min(std::abs(step),std::abs(e)),e):0.f;
    float ep=-.094f-pitch;
    pitch_speed+=(std::clamp(.95f*ep,-.32f,.32f)-pitch_speed)*-std::expm1(-dt/.24f);
    float dp=pitch_speed*dt;
    return {step,dp*ep>0?std::copysign(std::min(std::abs(dp),std::abs(ep)),ep):0.f};
  }
};
}
