#pragma once
#include <algorithm>
#include <cmath>

namespace crashout_drive {
struct Command { float throttle=0, steer=0, brake=0; bool reverse_gear=false, service_brake=false; };

// Game-side steering rack, powertrain and assists. Inputs are intentions, never
// world transforms: the VICE four-contact tyre/suspension solver still owns motion.
struct Handling {
    void reset() noexcept { *this=Handling{}; }
    // Body-local +X and positive Y yaw both point to camera-left behind a car
    // traveling along local +Z. Optional telemetry from the authoritative body.
    void observe(float lateral_speed_mps, float yaw_rate_rps) noexcept {
        side_=finite(lateral_speed_mps); yaw_=finite(yaw_rate_rps);
    }
    Command update(float dt,float speed,float accel,float brake_reverse,float right,bool handbrake) noexcept {
        speed=finite(speed); dt=std::clamp(finite(dt),0.f,.25f);
        accel=unit(accel); brake_reverse=unit(brake_reverse);
        right=std::clamp(finite(right),-1.f,1.f);
        if(dt<=0) return {power_,rack_,brake_,direction_<0,service_brake_};
        // Fixed upper integration stride keeps variable render rates and short hitches equivalent.
        const int count=std::max(1,static_cast<int>(std::ceil(dt*120.f)));
        for(int i=0;i<count;++i) step(dt/count,speed,accel,brake_reverse,right,handbrake);
        return {power_,rack_,brake_,direction_<0,service_brake_};
    }
private:
    float rack_=0,power_=0,brake_=0,side_=0,yaw_=0,slip_=0,shift_wait_=0;
    int direction_=1;
    bool service_brake_=false;
    static float finite(float v) noexcept {return std::isfinite(v)?v:0.f;}
    static float unit(float v) noexcept {return std::clamp(finite(v),0.f,1.f);}
    static float approach(float x,float goal,float rate,float dt) noexcept {
        return x+std::clamp(goal-x,-rate*dt,rate*dt);
    }
    static float smooth(float lo,float hi,float x) noexcept {
        const float t=unit((x-lo)/(hi-lo)); return t*t*(3.f-2.f*t);
    }
    void step(float dt,float speed,float accel,float brake_reverse,float right,bool hand) noexcept {
        const float v=std::abs(speed);
        // Full low-speed lock for parking; a fast road input uses a much smaller
        // effective rack angle. Analog steering has useful resolution near centre.
        const float shaped=right*(.62f+.38f*std::abs(right));
        const float lock=.045f+.955f/(1.f+v*v/(7.4f*7.4f));
        const float want=-shaped*lock;
        // A real skid is lateral speed opposing the body's yaw, not normal turn-in.
        // Catch only the excess, fade out on a deliberate handbrake slide or reverse.
        const float beta=std::atan2(side_,std::max(3.f,v));
        const float skid=smooth(.055f,.35f,std::abs(beta))*smooth(.04f,.5f,-std::copysign(1.f,beta)*yaw_)
                         *smooth(3.f,12.f,speed)*(hand?.12f:1.f);
        slip_+=(skid-slip_)*(-std::expm1(-dt*(skid>slip_?10.f:5.f)));
        const float correction=std::clamp(1.75f*beta,-.58f,.58f)*slip_;
        // While wheels are unwinding, damp sustained unwanted yaw. Decay the
        // assist as the player actively asks for lock; never rotate the body directly.
        const float unwind_yaw=-std::clamp(.48f*yaw_,-.56f,.56f)*
            smooth(2.f,9.f,speed)*(1.f-smooth(.02f,.65f,std::abs(right)))*(hand?.1f:1.f);
        const float target=std::clamp(want+correction+unwind_yaw,-1.f,1.f);
        const bool unwind=(target*rack_<0.f || std::abs(target)<std::abs(rack_));
        // The rack retains inertia on a quick key stab but centres/countersteers faster.
        const float rate=(unwind?4.8f:2.7f)*(.40f+.60f*lock);
        rack_=approach(rack_,target,rate,dt);
        float requested=0.f, service=0.f;
        const int demand=accel>.025f && brake_reverse<=.025f?1:
            brake_reverse>.025f && accel<=.025f?-1:0;
        if(accel>.025f && brake_reverse>.025f){
            service=std::max(accel,brake_reverse); shift_wait_=0;
        } else if(demand!=0){
            const float pedal=demand>0?accel:brake_reverse;
            if(demand*speed<-.22f){ service=pedal; shift_wait_=0; }
            else if(demand!=direction_ && v<=.24f && shift_wait_<.16f){
                service=pedal; shift_wait_+=dt;
            } else {
                direction_=demand; shift_wait_=0;
                // Progressive torque delivery, rearward maneuvering is deliberately slower.
                const float limit=demand>0 ?
                    (.25f+.75f/(1.f+.00085f*v*v))*(1.f-smooth(48.f,59.f,v)):
                    .54f*(1.f-smooth(5.5f,9.f,v));
                requested=demand*pedal*limit*(1.f-.38f*slip_);
            }
        } else {
            shift_wait_=0;
            // Engine drag when the driver lifts rather than instant braking or infinite coast.
            service=.042f*smooth(.15f,5.f,v);
        }
        // Service brake is the resolved driver request, not coast drag,
        // handbrake, post-release smoothing, or negative throttle.
        service_brake_=(demand!=0 || (accel>.025f && brake_reverse>.025f)) && service>0;
        if(hand){ requested=0; service=std::max(service,.88f); shift_wait_=0; }
        // Opposing trigger always commands braking before reversing the driven wheels.
        if(service>.09f || requested*power_<0) power_=0;
        power_=approach(power_,requested,std::abs(requested)>std::abs(power_)?2.45f:7.f,dt);
        brake_=approach(brake_,service,service>brake_?(hand?10.f:5.7f):9.f,dt);
        if(requested!=0 && brake_>.10f) power_=0; // no power surge on brake release
    }
};
} // namespace crashout_drive
