#pragma once

class ArcadeAudio {
public:
  void initialize(Context &context, EntityId player) {
    AudioSnapshot existing;
    station_ = 0;
    gain_.fill(0);
    available_.fill(false);
    active_ = context.read_audio(player,existing)==Result::success;
    if (!active_) return;
    for (unsigned i=0;i<available_.size();++i) {
      // Older districts only contain the first two emitters.
      available_[i] = context.read_audio(id(8420+i),existing)==Result::success;
      if (!available_[i] || !existing.playing) continue;
      gain_[i] = existing.gain;
      if (station_==0 || existing.gain>gain_[station_-1]) station_ = i+1;
    }
  }

  void next_station(Context &context) {
    if (!active_) return;
    do {
      station_ = (station_+1)%stations_.size();
    } while (station_ && !available_[station_-1]);
    context.log(LogLevel::info,stations_[station_]);
  }

  void reply(Context &context, EntityId contact) {
    if (active_) context.control_audio(contact,.8F,1.F,true,true);
  }

  void update(Context &context, EntityId player, const EntitySnapshot &car,
              const CharacterSnapshot &motion, bool seated, float dt) {
    if (!active_) return;
    const float pace = std::hypot(motion.velocity.x-motion.ground_velocity.x,
                                 motion.velocity.z-motion.ground_velocity.z);
    if (seated || pace < .18F || motion.ground_state != CharacterGroundState::grounded) {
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
    for (unsigned i=0;i<available_.size();++i) {
      if (!available_[i]) continue;
      const auto speaker = id(8420+i);
      context.set_render_mesh_pose(speaker,pose);
      const float desired = station_==i+1 ? (seated ? .85F : .22F) : 0.F;
      gain_[i] += (desired-gain_[i])*rate;
      context.control_audio(speaker,gain_[i],1.F,gain_[i]>.004F);
    }
#if !__has_include("motor_layers.hpp")
    // Legacy districts without an installed bank.
    const float velocity = std::hypot(car.linear_velocity.x,car.linear_velocity.z);
    context.control_audio(id(2), seated ? .31F : .09F,
                          std::clamp(.67F+velocity*.048F,.67F,1.48F),true);
#endif
  }

private:
  unsigned station_ = 0;
  static constexpr std::array<const char*,5> stations_{
    "Radio off", "Drift FM", "Citrus FM", "Relay FM", "Marea FM"};
  std::array<float,stations_.size()-1> gain_{};
  std::array<bool,stations_.size()-1> available_{};
  float stride_ = 0;
  bool active_ = false, left_ = false;
};
