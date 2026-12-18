#pragma once

class ArcadeAudio {
public:
  void initialize(Context &context, EntityId player) {
    AudioSnapshot existing{};
    station_=-1; gain_.fill(0); found_.fill(false); cursor_.fill(0);
    active_=context.read_audio(player,existing)==Result::success;
    float loudest=-1;
    for(int slot=0;slot<8;++slot){
      const auto& st=crashout_radio_catalog::slots[slot];
      for(unsigned j=0;j<st.count;++j){
        auto i=st.first+j;
        if(context.read_audio(id(crashout_radio_catalog::tracks[i].emitter),existing)!=Result::success)continue;
        found_[i]=true;
        if(existing.playing){gain_[i]=existing.gain;if(existing.gain>loudest){
          loudest=existing.gain;station_=slot;cursor_[slot]=j;
        }}
      }
      if(st.count && !found_[st.first+cursor_[slot]])for(unsigned j=0;j<st.count;++j)
        if(found_[st.first+j]){cursor_[slot]=j;break;}
    }
  }
  int tuned()const{return station_;}
  bool available(int s)const{
    if(s<0||s>=8)return false;
    const auto& st=crashout_radio_catalog::slots[s];
    return st.count && found_[st.first+cursor_[s]];
  }
  void select(int s){if(s==-1||available(s))station_=s;}
  const crashout_radio_catalog::Track* track()const{
    return available(station_)?&crashout_radio_catalog::tracks[crashout_radio_catalog::slots[station_].first+cursor_[station_]]:nullptr;
  }
  void next_station(Context &context){
    for(int i=station_+1;i<8;++i)if(available(i)){select(i);context.log(LogLevel::info,crashout_radio_catalog::slots[i].name);return;}
    select(-1);context.log(LogLevel::info,"Radio off");
  }
  void reply(Context &context, EntityId contact) {
    if (active_) context.control_audio(contact,.8F,1.F,true,true);
  }

  void update(Context &context, EntityId player, const EntitySnapshot &car,
              const CharacterSnapshot &motion, bool seated, float dt) {
    const float pace = std::hypot(motion.velocity.x-motion.ground_velocity.x,
                                 motion.velocity.z-motion.ground_velocity.z);
    if (!active_ || seated || pace < .18F || motion.ground_state != CharacterGroundState::grounded) {
      stride_ = 0;
    } else {
      const float step_length = std::clamp(.56F+.087F*pace,.57F,.96F);
      stride_ += pace*dt;
      if (stride_ >= step_length) {
        stride_ = std::fmod(stride_,step_length);
        left_ = !left_;
        context.control_audio(player,.31F+std::min(.29F,.064F*pace),
                              left_ ? .96F : 1.04F,true,true);
      }
    }
    const float rate = -std::expm1(-dt/.13F);
    const auto &rotation = car.rotation;
    const auto offset = rotate({rotation[0],rotation[1],rotation[2],rotation[3]},
                               {0,.21F,.38F});
    RenderMeshPose pose;
    pose.position[0] = car.position[0]+offset.x;
    pose.position[1] = car.position[1]+offset.y;
    pose.position[2] = car.position[2]+offset.z;
    std::copy_n(rotation,4,pose.rotation);
    int selected=-1;
    if(available(station_)){
      const auto& st=crashout_radio_catalog::slots[station_];unsigned& cursor=cursor_[station_];
      selected=static_cast<int>(st.first+cursor);
      AudioSnapshot state{};
      if(st.count>1 && context.read_audio(id(crashout_radio_catalog::tracks[selected].emitter),state)==Result::success &&
         state.duration>0 && !state.looping && state.time>=state.duration-0.00005){
        const float carry_gain=gain_[selected];
        gain_[selected]=0;
        context.control_audio(id(crashout_radio_catalog::tracks[selected].emitter),0,1,false,true);
        for(unsigned next=1;next<=st.count;++next){
          unsigned j=(cursor+next)%st.count;
          if(found_[st.first+j]){cursor=j;break;}
        }
        selected=static_cast<int>(st.first+cursor);
        gain_[selected]=carry_gain;
        context.control_audio(id(crashout_radio_catalog::tracks[selected].emitter),carry_gain,1,true,true);
      }
    }
    for (unsigned i=0;i<found_.size();++i) {
      if (!found_[i]) continue;
      if(static_cast<int>(i)!=selected && gain_[i]<=0)continue;
      const auto speaker = id(crashout_radio_catalog::tracks[i].emitter);
      context.set_render_mesh_pose(speaker,pose);
      const float desired = selected==static_cast<int>(i) ? (seated ? .85F : .22F) : 0.F;
      gain_[i] += (desired-gain_[i])*rate;
      if(desired==0 && gain_[i]<=.004F)gain_[i]=0;
      context.control_audio(speaker,gain_[i],1.F,gain_[i]>0);
    }
    // Engine sound follows the authoritative car speed and changes pitch under load.
    const float velocity = std::hypot(car.linear_velocity.x,car.linear_velocity.z);
    if(active_)context.control_audio(id(2), seated ? .31F : .09F,
                          std::clamp(.67F+velocity*.048F,.67F,1.48F),true);
  }

private:
  int station_=-1;
  std::array<unsigned,8> cursor_{};
  std::array<float,crashout_radio_catalog::track_count> gain_{};
  std::array<bool,crashout_radio_catalog::track_count> found_{};
  float stride_ = 0;
  bool active_ = false, left_ = false;
};
