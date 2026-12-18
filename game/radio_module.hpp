// Production adapter: keep the host's normal game callbacks, add car radio only.
#pragma once
#include "radio_catalog.generated.hpp"
#include "radio_emitter.hpp"
#include "radio_focus.hpp"
#include "radio_hud.hpp"
#include "radio_pad.hpp"
#include "radio_wheel.hpp"
#include <algorithm>
#include <array>
#include <cstdio>

namespace crashout::radio {
inline EntityId id(unsigned n) {
    EntityId v{}; v.bytes[0]=0xc9; v.bytes[6]=0x40; v.bytes[8]=0x80;
    for(int i=15;i>=12;--i){v.bytes[i]=static_cast<unsigned char>(n);n>>=8;}
    return v;
}

class Receiver {
    std::array<unsigned,8> cursor_{};
    std::array<bool,crashout_radio_catalog::track_count> found_{};
    int station_=-1, audible_=-1;
public:
    void discover(Context &c) {
        for(unsigned i=0;i<found_.size();++i){
            AudioSnapshot s{};
            found_[i]=c.read_audio(id(crashout_radio_catalog::tracks[i].emitter),s)==Result::success;
        }
        for(unsigned slot=0;slot<8;++slot){
            const auto &st=crashout_radio_catalog::slots[slot];
            for(unsigned j=0;j<st.count;++j) if(found_[st.first+j]){cursor_[slot]=j;break;}
        }
    }
    bool available(int slot) const {
        if(slot<0 || slot>=8) return false;
        const auto &s=crashout_radio_catalog::slots[slot];
        return s.count && found_[s.first+cursor_[slot]];
    }
    int tuned() const {return station_;}
    void select(int s) {if(s==-1 || available(s)) station_=s;}
    const crashout_radio_catalog::Track* track() const {
        return available(station_)?&crashout_radio_catalog::tracks[crashout_radio_catalog::slots[station_].first+cursor_[station_]]:nullptr;
    }
    void silence(Context &c) {
        if(audible_>=0) (void)c.control_audio(id(crashout_radio_catalog::tracks[audible_].emitter),0,1,false);
        audible_=-1;
    }
    void update(Context &c,EntityId vehicle) {
        if(!available(station_)){silence(c);return;}
        EntitySnapshot car{};
        if(c.read_entity(vehicle,car)!=Result::success){silence(c);return;}
        auto &i=cursor_[station_]; const auto &st=crashout_radio_catalog::slots[station_];
        int next=static_cast<int>(st.first+i);
        if(audible_==next && st.count>1){
            AudioSnapshot a{};
            if(c.read_audio(id(crashout_radio_catalog::tracks[next].emitter),a)==Result::success
                  && a.duration>0 && !a.looping && (!a.playing || a.time>=a.duration-.00005)){
                for(unsigned n=1;n<=st.count;++n){
                    unsigned j=(i+n)%st.count;
                    if(found_[st.first+j]){i=j;break;}
                }
                silence(c);next=static_cast<int>(st.first+i);
            }
        }
        const bool change=next!=audible_;
        if(change) silence(c);
        RenderMeshPose p{};std::copy_n(car.position,3,p.position);std::copy_n(car.rotation,4,p.rotation);
        if(tune_emitter(c,id(crashout_radio_catalog::tracks[next].emitter),p,0.85F,true,change)==Result::success) audible_=next;
        else silence(c);
    }
};
#include "radio_controls.hpp"

template<class Base> class WithRadio final : public Game {
    Base base_;
    Receiver audio_;
    RadioControls controls_;
    bool mounted_=false;
public:
    bool on_start(Context &c) override {
        if(!base_.on_start(c)) return false;
        audio_.discover(c);
        return true;
    }
    void on_event(Context &c,const Event &e) override {
        if(!controls_.event(c,e,audio_)) base_.on_event(c,e);
    }
    void on_update(Context &c,double dt) override {
        base_.on_update(c,dt);
        CharacterAttachmentSnapshot seat{};
        mounted_=c.read_character_attachment(id(1),seat)==Result::success && seat.attached;
        controls_.poll(crashout_radio_native::poll(),mounted_,audio_);
        if(mounted_) audio_.update(c,seat.carrier); else audio_.silence(c);
    }
    void on_frame(Context &c,Frame &f) override {
        base_.on_frame(c,f);
        auto v=controls_.view(audio_);
        v.visible=v.visible&&mounted_;
        crashout_radio::request_focus(f,v.visible);
        crashout_radio_native::present(v);
    }
    void on_stop(Context &c) override {
        audio_.silence(c);crashout_radio_native::shutdown();base_.on_stop(c);
    }
};
}
