// Game-specific input-to-role bindings. VICE owns native sampling, camera,
// movement, steering, radio selection, and lamp policy; no private poller.
#pragma once
#include <vice/runtime/standard_gameplay_camera.hpp>
#include <vice/runtime/radio/wheel_selection.hpp>
#include <vice/runtime/radio/native_wheel.hpp>
#include <vice/runtime/module_api.hpp>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>

#ifndef VICE_GAME_SDK_VEHICLE_LAMP_DRIVER_V1
#error "CRASHOUT requires the versioned VICE shared vehicle lamp SDK"
#endif

namespace crashout_gamepad {
using namespace vice::runtime::module;
namespace gp=vice::runtime::module::gameplay;
namespace radio=vice::runtime::radio_ui;
inline EntityId ent(unsigned n){EntityId i{};i.bytes[0]=0xc9;i.bytes[6]=0x40;i.bytes[8]=0x80;for(int j=0;j<4;++j)i.bytes[15-j]=static_cast<unsigned char>(n>>(8*j));return i;}
inline bool same(EntityId a,EntityId b){return std::memcmp(a.bytes,b.bytes,16)==0;}

struct PadActions {bool mount=false,talk=false,cycle=false,jump=false;};

class Controller {
    gp::Handling handling_;
    VehicleLampDriver lamps_;
    radio::KeyboardWheel radio_keys_;
    radio::Selector radio_selection_;
    std::array<bool,8> keys_{};
    bool focused_=true,seated_=false,space_=false,jog_=false,radio_presented_=false;
    bool lamp_key_held_=false,lamp_key_edge_=false,lamp_pad_edge_=false;
    GamepadSnapshot pad_{};
    std::uint64_t previous_sequence_=0;
    bool seen_sequence_=false,pad_ready_=false;
    static constexpr auto buttons_mask=(1U<<14U)-1U;

    [[nodiscard]] static bool valid_pad(const GamepadSnapshot& p) noexcept {
        auto s=[](float a){return std::isfinite(a)&&a>=-1.F&&a<=1.F;};
        auto t=[](float a){return std::isfinite(a)&&a>=0.F&&a<=1.F;};
        return p.size>=sizeof(p)&&p.connected==1&&p.focused==1&&p.armed==1&&p.sequence!=0&&p.reserved==0&&
            ((p.buttons|p.pressed|p.released)&~buttons_mask)==0&&s(p.left_x)&&s(p.left_y)&&s(p.right_x)&&s(p.right_y)&&
            t(p.left_trigger)&&t(p.right_trigger);
    }
    [[nodiscard]] bool held(GamepadButton b) const noexcept {return (pad_.buttons&gamepad_mask(b))!=0;}
    void clear_lamp_edges() noexcept {lamp_key_edge_=lamp_pad_edge_=false;}
    [[nodiscard]] gp::Stick keyboard_move() const noexcept {
        return {float(keys_[3]||keys_[7])-float(keys_[2]||keys_[6]),
                float(keys_[0]||keys_[4])-float(keys_[1]||keys_[5])};
    }
public:
    gp::CameraController camera;
    [[nodiscard]] bool seated()const noexcept{return seated_;}
    [[nodiscard]] bool focused()const noexcept{return focused_;}
    [[nodiscard]] bool radio_active()const noexcept{return radio_selection_.active();}
    // Frame callback records only a successfully presented native view for
    // this exact opening; no tune is allowed before any actual visible frame.
    void note_radio_presentation(bool presented) noexcept {radio_presented_=radio_selection_.active()&&presented;}

    [[nodiscard]] int radio_preview()const noexcept{return radio_selection_.preview();}
    [[nodiscard]] bool radio_owns()const noexcept{return radio_keys_.owns_input()||radio_selection_.owns_input();}
    [[nodiscard]] bool jog()const noexcept{return jog_;}
    void toggle_jog()noexcept{jog_=!jog_;}

    void set_seated(Context& c,EntityId vehicle,bool next) noexcept {
        if(seated_==next)return;
        if(seated_&&!next)lamps_.release(c,vehicle);
        seated_=next;handling_.reset();clear_lamp_edges();
        if(!next){radio_keys_.reset();radio_selection_.cancel();radio_presented_=false;}
    }

    // Writable event callback. The wheel owns its keys/mouse only after a
    // real admitted scene/provider. Unrelated game actions remain in game.cpp.
    bool event(Context& c,const Event& e,bool eligible,EntityId actor) noexcept {
        using E=EventKind;using K=Key;
        if(e.kind==E::window_focus_changed){
            focused_=(e.flags&1U)!=0;keys_.fill(false);space_=false;pad_={};pad_ready_=false;
            clear_lamp_edges();lamp_key_held_=false;handling_.reset();camera.reset_input();radio_selection_.cancel();radio_presented_=false;
            (void)radio_keys_.event(e,false,false);return true;
        }
        if(!focused_)return true;
        if(radio_keys_.event(e,eligible,radio_selection_.owner()==radio::Owner::pad))return true;
        const bool owns=radio_owns();
        if(e.kind==E::mouse_button&&e.code==1U){
            const bool down=(e.flags&1U)!=0;
            if(!down||!owns)camera.mouse_button(down);
            return true;
        }
        if(e.kind==E::mouse_move){camera.mouse_move(float(e.delta_x),float(e.delta_y),owns);return true;}
        if(e.kind!=E::key)return false;
        const auto k=static_cast<K>(e.code);const bool down=(e.flags&1U)!=0,fresh=down&&(e.flags&2U)==0;
        constexpr std::array<K,8> dirs={K::w,K::s,K::a,K::d,K::up,K::down,K::left,K::right};
        for(unsigned i=0;i<dirs.size();++i)if(dirs[i]==k){keys_[i]=down;return true;}
        if(k==K::space){space_=down;return true;}
        if(k==K::l){if(fresh&&!lamp_key_held_&&seated_&&!owns)lamp_key_edge_=!lamp_key_edge_;lamp_key_held_=down;return true;}
        if(!fresh)return false;
        if(k==K::c){(void)camera.cycle(owns);return true;}
        if(k==K::q||k==K::r){camera.nudge(k==K::q?-.26179939F:.26179939F,owns);return true;}
        if(k==K::b){if(!owns)camera.shoulder();return true;}
        if(k==K::z||k==K::x){(void)camera.change_fov(k==K::z?-.06981317F:.06981317F,owns);return true;}
        if(k==K::v||k==K::n){EntitySnapshot snapshot{};if(!owns&&c.read_entity(actor,snapshot)==Result::success)(void)camera.inspect(snapshot,k==K::n,owns);return true;}
        return owns; // no interaction/action can leak through a modal picker
    }

    // One engine-owned authoritative sample per simulation update. No local
    // GameController/XInput, no frame poll and no synthetic action release.
    template<class Receiver> PadActions sample(Context& c,bool eligible,Receiver& receiver) noexcept {
        GamepadSnapshot p{};
        if(c.read_gamepad(p)!=Result::success)p={};
        const bool valid=focused_&&valid_pad(p);
        const bool fresh=valid&&(!seen_sequence_||(p.sequence>previous_sequence_&&p.sequence-previous_sequence_==1));
        if(p.sequence&&(!seen_sequence_||p.sequence>previous_sequence_)){previous_sequence_=p.sequence;seen_sequence_=true;}
        // A repeated/gapped/unavailable transport cannot supply held motion
        // or replay an edge. Observe a fresh physical neutral before rearming
        // this consumer even if the host's earlier armed bit was still set.
        bool usable=false,neutral=false;
        if(!fresh)pad_ready_=false;
        else if(pad_ready_)usable=true;
        else{
            neutral=p.buttons==0&&p.pressed==0&&p.released==0&&std::hypot(p.left_x,p.left_y)<=.15F&&
                std::hypot(p.right_x,p.right_y)<=.15F&&p.left_trigger<=.045F&&p.right_trigger<=.045F;
            if(neutral)pad_ready_=true;
        }
        pad_=usable?p:GamepadSnapshot{};
        if(!usable){
            clear_lamp_edges_pad();
            if(neutral){p.pressed=p.released=0;} // neutral may arm radio, never an action
            else p.connected=p.focused=p.armed=0; // cancels stale pad-owned wheel
        }
        const bool radio_eligible=eligible&&focused_;
        if(!radio_selection_.active())radio_presented_=false;
        const auto k=radio_keys_.take(radio_eligible,radio_selection_.owner()==radio::Owner::pad);
        if(auto choice=radio_selection_.keyboard(k,radio_eligible,receiver.tuned(),receiver);choice&&radio_presented_)
            (void)receiver.select(c,*choice);
        if(auto choice=radio_selection_.gamepad(p,radio_eligible,receiver.tuned(),receiver);choice&&radio_presented_)
            (void)receiver.select(c,*choice);
        if(!radio_selection_.active())radio_presented_=false;
        PadActions actions{};
        if(!usable||radio_owns()){if(radio_owns())clear_lamp_edges();return actions;}
        auto edge=[&](GamepadButton b){return (p.pressed&gamepad_mask(b))!=0;};
        actions.mount=edge(GamepadButton::face_north);actions.cycle=edge(GamepadButton::view);
        actions.talk=!seated_&&edge(GamepadButton::dpad_right);
        actions.jump=!seated_&&edge(GamepadButton::face_west);
        if(seated_&&edge(GamepadButton::dpad_up))lamp_pad_edge_=!lamp_pad_edge_;
        return actions;
    }
    void clear_lamp_edges_pad() noexcept {lamp_pad_edge_=false;}
    void cancel_radio() noexcept {radio_keys_.reset();radio_selection_.cancel();radio_presented_=false;camera.reset_input();}
    void invalidate() noexcept {keys_.fill(false);space_=false;pad_={};pad_ready_=false;lamp_key_held_=false;clear_lamp_edges();handling_.reset();cancel_radio();}


    [[nodiscard]] gp::Stick movement() const noexcept {
        if(!focused_)return {};
        const auto analog=gp::shape_stick(pad_.left_x,pad_.left_y);
        return (analog.x||analog.y)?analog:gp::normalize_demand(keyboard_move());
    }
    [[nodiscard]] bool analog_movement() const noexcept {const auto v=gp::shape_stick(pad_.left_x,pad_.left_y);return v.x!=0||v.y!=0;}
    [[nodiscard]] gp::Stick measured(const CharacterSnapshot& p) const noexcept {
        return {p.velocity.x-p.ground_velocity.x,p.velocity.z-p.ground_velocity.z};
    }
    void advance_camera(const CharacterSnapshot& p,const EntitySnapshot* car,float dt) noexcept {
        camera.advance(movement(),gp::shape_stick(pad_.right_x,pad_.right_y),measured(p),car,
                       held(GamepadButton::right_thumb),radio_owns(),focused_,dt);
    }
    Result walk(Context& c,EntityId actor,const CharacterSnapshot& p,float dt,bool jump) noexcept {
        const auto demand=gp::camera_relative(movement(),camera.movement_basis());
        const auto command=gp::ground_velocity_command(measured(p),demand,analog_movement(),
            space_||held(GamepadButton::face_south),jog_,dt);
        const float boost=jump&&p.ground_state==CharacterGroundState::grounded?4.4F:0.F;
        return c.control_character(actor,{command.x,0,command.y},boost);
    }
    // Vehicle motion belongs to the shared rack/powertrain; lighting tracks
    // accepted service intent and gearbox, never drag/handbrake approximation.
    Result drive(Context& c,EntityId car,const VehicleSnapshot& v,const EntitySnapshot& body,float dt) noexcept {
        if(!seated_||!std::isfinite(v.forward_speed)||!gp::valid_pose_entity(body)||
           !std::isfinite(body.linear_velocity.x)||!std::isfinite(body.linear_velocity.z)||!std::isfinite(body.angular_velocity.y)){
            clear_lamp_edges();return Result::invalid_argument;
        }
        const float h=gp::heading(body);
        handling_.observe(body.linear_velocity.x*std::cos(h)-body.linear_velocity.z*std::sin(h),body.angular_velocity.y);
        const auto kb=keyboard_move(),st=gp::shape_stick(pad_.left_x,pad_.left_y);
        const auto cmd=handling_.update(dt,v.forward_speed,std::max(std::max(kb.y,0.F),gp::shape_trigger(pad_.right_trigger)),
            std::max(std::max(-kb.y,0.F),gp::shape_trigger(pad_.left_trigger)),std::clamp(kb.x+st.x,-1.F,1.F),
            space_||held(GamepadButton::right_shoulder));
        const auto result=c.control_vehicle(car,cmd.throttle,cmd.steer,cmd.brake);
        if(result==Result::success)(void)lamps_.apply(c,car,lamp_key_edge_!=lamp_pad_edge_,cmd.reverse_gear,cmd.service_brake);
        clear_lamp_edges();return result;
    }
};
} // namespace crashout_gamepad
