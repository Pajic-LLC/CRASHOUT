#pragma once

// Game-owned station catalogue and authored emitter roles. VICE owns
// continuous audio programs and the shared radio selector/native wheel.
// Original neutral catalog artwork/title metadata is the exact public #15
// catalog. The owner's local station bank remains a separate private asset.
class ArcadeAudio {
  using Station=crashout_radio_catalog::Station;
  using Track=crashout_radio_catalog::Track;
  struct Channel {
    std::array<EntityId,64> cues{};
    std::array<unsigned,64> track{};
    unsigned count=0;
    EntityId output{};
    float gain=0;
    bool available=false,relative=false,silence_pending=false;
    AudioProgramSnapshot program{};
  };
  std::array<Channel,8> channels_{};
  int tuned_=-1;
  float stride_=0;
  bool footsteps_=false,left_=false;

  void fail(Context& c,int slot,const char* why){
    auto& channel=channels_[slot];
    channel.silence_pending=c.control_audio(channel.output,0,1,false,false)!=Result::success;
    channel.available=false;
    if(tuned_==slot)tuned_=-1;
    c.log(LogLevel::warning,why);
    if(channel.silence_pending)c.log(LogLevel::error,"CRASHOUT station: output silence unconfirmed; retrying");
  }
  static bool program_valid(const AudioProgramSnapshot& p,unsigned count){
    return p.size>=sizeof(p)&&p.cue_count==count&&p.cue_index<count&&p.cycle_frames>0&&p.program_frame<p.cycle_frames;
  }
public:
  void initialize(Context& c,EntityId player){
    AudioSnapshot footsteps{};footsteps_=c.read_audio(player,footsteps)==Result::success;
    channels_={};tuned_=-1;
    float gain=-1;
    for(int slot=0;slot<8;++slot){
      const auto& source=crashout_radio_catalog::slots[slot];auto& out=channels_[slot];
      if(source.count>out.cues.size()||source.first>crashout_radio_catalog::track_count||
         source.count>crashout_radio_catalog::track_count-source.first)continue;
      AudioSnapshot previous{};
      for(unsigned j=0;j<source.count;++j){
        const unsigned track=source.first+j;
        const auto emitter=id(crashout_radio_catalog::tracks[track].emitter);
        AudioSnapshot existing{};
        if(c.read_audio(emitter,existing)!=Result::success||existing.size<sizeof(existing))continue;
        if(!out.count){out.output=emitter;previous=existing;}
        out.cues[out.count]=emitter;out.track[out.count]=track;++out.count;
      }
      if(!out.count)continue;
      // Each cue is an actual authored audio-emitter entity (not a resource
      // ID). Binding one shared program to its selected output preserves the
      // saved phase when already playing and starts every untuned broadcast
      // on VICE's continuous timeline with zero gain, not a new song restart.
      if(c.bind_audio_program(out.output,out.cues.data(),out.count)!=Result::success||
         c.set_audio_program_listener_relative(out.output,false)!=Result::success||
         c.read_audio_program(out.output,out.program)!=Result::success||!program_valid(out.program,out.count)){
        fail(c,slot,"CRASHOUT station: program admission rejected");continue;
      }
      bool others_silent=true;
      for(unsigned j=1;j<out.count;++j)
        others_silent=c.control_audio(out.cues[j],0,1,false,false)==Result::success&&others_silent;
      out.gain=previous.playing==1&&std::isfinite(previous.gain)?std::clamp(previous.gain,0.F,1.F):0.F;
      if(!others_silent||c.control_audio(out.output,out.gain,1,true,false)!=Result::success){
        fail(c,slot,"CRASHOUT station: initial audio route rejected");continue;
      }
      out.available=true;
      if(out.gain>.004F&&out.gain>gain){tuned_=slot;gain=out.gain;}
    }
  }
  [[nodiscard]] bool available(int slot)const noexcept{return slot>=0&&slot<8&&channels_[slot].available;}
  [[nodiscard]] bool admitted()const noexcept{for(const auto& c:channels_)if(c.available)return true;return false;}
  [[nodiscard]] int tuned()const noexcept{return tuned_;}
  [[nodiscard]] const Track* track(int slot)const noexcept{
    if(!available(slot))return nullptr;
    const auto& c=channels_[slot];
    if(!program_valid(c.program,c.count))return nullptr;
    return &crashout_radio_catalog::tracks[c.track[c.program.cue_index]];
  }
  bool select(Context& c,int slot){
    if(slot==-1){tuned_=-1;c.log(LogLevel::info,"Radio off");return true;}
    if(!available(slot))return false;
    auto& channel=channels_[slot];AudioProgramSnapshot current{};
    if(c.read_audio_program(channel.output,current)!=Result::success||!program_valid(current,channel.count)){
      fail(c,slot,"CRASHOUT station: program unavailable at tune");return false;
    }
    // Admission/preview never changes the broadcast cursor. On release prove
    // accepted output command at its current gain before changing tuned state.
    if(c.control_audio(channel.output,channel.gain,1,true,false)!=Result::success){
      fail(c,slot,"CRASHOUT station: tune route rejected");return false;
    }
    channel.program=current;tuned_=slot;
    c.log(LogLevel::info,crashout_radio_catalog::slots[slot].name);return true;
  }
  [[nodiscard]] vice::runtime::radio_ui::View view(bool open,int preview)const noexcept {
    vice::runtime::radio_ui::View v{};v.visible=open&&admitted();v.tuned=tuned_;v.hover=preview;
    if(const auto* now=track(preview)){v.title=now->title;v.artist=now->artist;}
    for(int slot=0;slot<8;++slot)if(available(slot)){
      const auto& s=crashout_radio_catalog::slots[slot];v.slots[slot]={s.name,s.logo,s.bytes,true};
    }
    return v;
  }
  void reply(Context& c,EntityId contact){if(footsteps_)(void)c.control_audio(contact,.8F,1.F,true,true);}

  void update(Context& c,EntityId player,const EntitySnapshot& car,
              const CharacterSnapshot& motion,bool seated,float dt){
    if(footsteps_){
      const float pace=std::hypot(motion.velocity.x-motion.ground_velocity.x,motion.velocity.z-motion.ground_velocity.z);
      if(seated||pace<.18F||motion.ground_state!=CharacterGroundState::grounded)stride_=0;
      else{
        const float step_length=std::clamp(.56F+.087F*pace,.57F,.96F);stride_+=pace*dt;
        if(stride_>=step_length){stride_=std::fmod(stride_,step_length);left_=!left_;
          (void)c.control_audio(player,.31F+std::min(.29F,.064F*pace),left_?.96F:1.04F,true,true);}
      }
    }
    const float rate=-std::expm1(-dt/.13F);const auto& rotation=car.rotation;
    const auto offset=rotate({rotation[0],rotation[1],rotation[2],rotation[3]},{0,.21F,.38F});
    RenderMeshPose pose{};
    pose.position[0]=car.position[0]+offset.x;pose.position[1]=car.position[1]+offset.y;pose.position[2]=car.position[2]+offset.z;
    std::copy_n(rotation,4,pose.rotation);
    for(int slot=0;slot<8;++slot){
      auto& channel=channels_[slot];
      if(channel.silence_pending){
        if(c.control_audio(channel.output,0,1,false,false)==Result::success)channel.silence_pending=false;
        continue;
      }
      if(!available(slot))continue;
      if(channel.relative!=seated){
        if(c.set_audio_program_listener_relative(channel.output,seated)!=Result::success){
          fail(c,slot,"CRASHOUT station: carrier/listener route rejected");continue;
        }
        channel.relative=seated;
      }
      // A cabin uses VICE listener-relative audio. On foot only a real
      // successful car-relative emitter pose may supply exterior bleed; no
      // sound remains behind at a stale world position. Programs keep running
      // when muted/untuned, independent of the native UI focus effect.
      const bool exterior=!seated&&tuned_==slot;
      const bool moved=exterior&&c.set_render_mesh_pose(channel.output,pose)==Result::success;
      const float desired=tuned_==slot?(seated?.85F:(moved?.22F:0.F)):0.F;
      float next=channel.gain+(desired-channel.gain)*rate;
      if(!seated&&!moved)next=0;
      if(std::abs(next-desired)<.0005F)next=desired;
      // No repeated commands for already-muted continuous programs.
      if((next!=channel.gain&&c.control_audio(channel.output,next,1,true,false)!=Result::success)||
         c.read_audio_program(channel.output,channel.program)!=Result::success||!program_valid(channel.program,channel.count)){
        fail(c,slot,"CRASHOUT station: broadcast update rejected");
      }else channel.gain=next;
    }
    if(footsteps_){
      const float velocity=std::hypot(car.linear_velocity.x,car.linear_velocity.z);
      (void)c.control_audio(id(2),seated?.31F:.09F,std::clamp(.67F+velocity*.048F,.67F,1.48F),true);
    }
  }
};
