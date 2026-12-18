#pragma once

class ArcadeAudio {
public:
  void initialize(Context &context, EntityId player) {
    AudioSnapshot existing{};
    station_=-1; gain_.fill(0); found_.fill(false); cursor_.fill(0);
    program_.fill(false); output_.fill(0); cues_.fill(0);
    active_=context.read_audio(player,existing)==Result::success;
    // A bound station broadcasts at zero gain when untuned. Positive legacy
    // audio gain is useful only when restoring a checkpoint without RadioState.
    float loudest=.004F;
    for(int slot=0;slot<8;++slot){
      const auto& st=crashout_radio_catalog::slots[slot];
      std::array<EntityId,crashout_radio_catalog::track_count> emitters{};
      unsigned count=0;
      for(unsigned j=0;j<st.count;++j){
        const auto i=st.first+j;
        auto speaker=id(crashout_radio_catalog::tracks[i].emitter);
        if(context.read_audio(speaker,existing)!=Result::success)continue;
        found_[i]=true; emitters[count]=speaker; cues_[st.first+count++]=i;
        if(existing.playing){gain_[i]=existing.gain;if(existing.gain>loudest){
          loudest=existing.gain;station_=slot;cursor_[slot]=j;
        }}
      }
      if(!count)continue;
      if(!found_[st.first+cursor_[slot]])cursor_[slot]=cues_[st.first]-st.first;
      output_[slot]=cues_[st.first];
      // The first cue is the spatial output. Every station starts at a
      // reproducible, different point on a fresh world; VICE prefers the
      // checkpoint's exact output phase when its emitter is already playing.
      constexpr std::uint64_t phase_seconds[]{0,17,43,71,109,137,163,197};
      program_[slot]=bind_program(context,emitters.data(),count,48'000*phase_seconds[slot]);
      if(!program_[slot])continue;
      for(unsigned j=1;j<count;++j){
        const unsigned i=cues_[st.first+j];
        if(gain_[i]>0 || (context.read_audio(emitters[j],existing)==Result::success&&existing.playing))
          context.control_audio(emitters[j],0.F,1.F,false);
        gain_[i]=0.F;
      }
    }
    refresh_program(context);
  }
  void refresh_program(Context &context){
    if(station_<0 || !program_[station_])return;
    const auto &st=crashout_radio_catalog::slots[station_];
    const auto i=output_[station_];
    unsigned cue=0,count=0;
    if(read_program(context,id(crashout_radio_catalog::tracks[i].emitter),cue,count)
       && count<=st.count && cue<count)
      cursor_[station_]=cues_[st.first+cue]-st.first;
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
    refresh_program(context);
    int selected=-1;
    if(available(station_)&&!program_[station_]){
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
      if (!found_[i] || program_track(i)) continue;
      if(static_cast<int>(i)!=selected && gain_[i]<=0)continue;
      const auto speaker = id(crashout_radio_catalog::tracks[i].emitter);
      context.set_render_mesh_pose(speaker,pose);
      const float desired = selected==static_cast<int>(i) ? (seated ? .85F : .22F) : 0.F;
      gain_[i] += (desired-gain_[i])*rate;
      if(desired==0 && gain_[i]<=.004F)gain_[i]=0;
      context.control_audio(speaker,gain_[i],1.F,gain_[i]>0);
    }
    // Programs stay enabled at gain zero. The mixer supplies continuous
    // station time and sample-exact transitions independent of this tick.
    for(int slot=0;slot<8;++slot){
      if(!program_[slot])continue;
      const unsigned i=output_[slot];
      const float desired=station_==slot ? (seated ? .85F : .22F) : 0.F;
      if(gain_[i]==0.F&&desired==0.F)continue;
      gain_[i]+=(desired-gain_[i])*rate;
      if(desired==0.F&&gain_[i]<=.004F)gain_[i]=0.F;
      const auto speaker=id(crashout_radio_catalog::tracks[i].emitter);
      context.set_render_mesh_pose(speaker,pose);
      context.control_audio(speaker,gain_[i],1.F,true,false);
    }
    // Engine sound follows the authoritative car speed and changes pitch under load.
    const float velocity = std::hypot(car.linear_velocity.x,car.linear_velocity.z);
    if(active_)context.control_audio(id(2), seated ? .31F : .09F,
                          std::clamp(.67F+velocity*.048F,.67F,1.48F),true);
  }

private:
  template<class C>
  static bool bind_program(C &context,const EntityId *cues,unsigned count,std::uint64_t phase){
    if constexpr(requires(C &c, EntityId e, typename C::AudioProgramSnapshot &s){
      c.bind_audio_program(e,cues,count,phase);
      c.read_audio_program(e,s);
    }){
      return context.bind_audio_program(cues[0],cues,count,phase)==Result::success;
    }else{
      return false;
    }
  }
  template<class C>
  static bool read_program(C &context,EntityId output,unsigned &cue,unsigned &count){
    if constexpr(requires(C &c,typename C::AudioProgramSnapshot &s){c.read_audio_program(output,s);}){
      typename C::AudioProgramSnapshot snapshot{};
      if(context.read_audio_program(output,snapshot)!=Result::success)return false;
      cue=snapshot.cue_index;count=snapshot.cue_count;return true;
    }else{
      return false;
    }
  }
  bool program_track(unsigned i)const{
    for(int slot=0;slot<8;++slot){
      const auto &st=crashout_radio_catalog::slots[slot];
      if(program_[slot] && i>=st.first && i-st.first<st.count)return true;
    }
    return false;
  }
  int station_=-1;
  std::array<bool,8> program_{};
  std::array<unsigned,8> output_{};
  std::array<unsigned,crashout_radio_catalog::track_count> cues_{};
  std::array<unsigned,8> cursor_{};
  std::array<float,crashout_radio_catalog::track_count> gain_{};
  std::array<bool,crashout_radio_catalog::track_count> found_{};
  float stride_ = 0;
  bool active_ = false, left_ = false;
};
