// Private implementation included in the CRASHOUT radio module namespace.
class RadioControls {
  crashout_radio::Wheel wheel_;
  bool focused_=true, previous_hold_=false, pad_armed_=false;
  bool seated(Context& c)const{
    CharacterAttachmentSnapshot seat;
    return c.read_character_attachment(id(1),seat)==Result::success&&seat.attached;
  }
 public:
  void announce(Context& c,const Receiver& audio){
    auto* t=audio.track(); if(!t){c.log(LogLevel::info,"Radio off");return;}
    char message[1024];std::snprintf(message,sizeof(message),"Radio: %s | %s | %s",crashout_radio_catalog::slots[audio.tuned()].name,t->title,t->artist);
    c.log(LogLevel::info,message);
  }
  bool event(Context& c,const Event& e,Receiver& audio){
    using crashout_radio::Owner;
    if(e.kind==EventKind::window_focus_changed){
      focused_=(e.flags&1)!=0;wheel_.cancel();pad_armed_=false;return false;
    }
    if(!focused_)return false;
    if(e.kind==EventKind::mouse_move && wheel_.owner==Owner::keyboard){
      wheel_.mouse(static_cast<float>(e.delta_x),static_cast<float>(e.delta_y),audio);return true;
    }
    if(e.kind!=EventKind::key)return false;
    auto k=static_cast<Key>(e.code);bool down=(e.flags&1)!=0, fresh=down && !(e.flags&2);
    if(k==Key::t){
      if (!seated(c) && !wheel_.active()) return false;
      if(fresh&&seated(c))wheel_.begin(Owner::keyboard,audio.tuned());
      if(!down && wheel_.owner==Owner::keyboard){
        if(seated(c))wheel_.finish(Owner::keyboard,audio);else wheel_.cancel();
      }
      return true;
    }
    if(!wheel_.active())return false;
    if(k==Key::escape){if(fresh)wheel_.cancel();return true;}
    if(k==Key::digit_0){if(fresh)wheel_.choose_off();return true;}
    if(k==Key::left||k==Key::up||k==Key::right||k==Key::down){
      if(fresh)wheel_.cycle(audio,k==Key::left||k==Key::up?-1:1);
      // Let key-up reach normal driving to clear previously held arrows.
      return down;
    }
    return false;
  }
  void poll(const crashout_radio_native::Pad& p,bool in_car,Receiver& audio){
    using crashout_radio::Owner;
    if(!p.connected||!in_car||!focused_){
      if(!in_car||!focused_||wheel_.owner==Owner::pad)wheel_.cancel();
      previous_hold_=p.connected&&p.hold;pad_armed_=false;return;
    }
    if(!p.hold)pad_armed_=true;
    if(p.hold&&!previous_hold_&&pad_armed_)wheel_.begin(Owner::pad,audio.tuned());
    if(wheel_.owner==Owner::pad){
      if(p.cancel){wheel_.cancel();pad_armed_=false;}
      else if(!p.hold)wheel_.finish(Owner::pad,audio);
      else if(p.off)wheel_.choose_off();
      else wheel_.aim(p.x,p.y,audio);
    }
    previous_hold_=p.hold;
  }
  crashout_radio_native::View view(const Receiver& audio)const{
    crashout_radio_native::View v{};
    v.visible=wheel_.active();v.tuned=audio.tuned();v.hover=wheel_.hover;
    if(auto* t=audio.track()){v.title=t->title;v.artist=t->artist;}
    for(int i=0;i<8;++i){
      const auto& s=crashout_radio_catalog::slots[i];
      if(audio.available(i))v.slots[i]={s.name,s.logo,s.bytes,true};
    }
    return v;
  }
};
