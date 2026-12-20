#pragma once

class Locomotion {
public:
  void toggle_jog() { jogging_ = !jogging_; }

  float speed(bool sprint) const {
    return sprint ? 4.10F : jogging_ ? 2.43F : 1.28F;
  }

  Result animate(Context &context, EntityId actor, float speed, float seconds, bool seated) {
    if (seated) {
      blended_speed_ = 0;
      return context.control_animation(actor,2,1,true,true);
    }
    blended_speed_ += (speed-blended_speed_)*-std::expm1(-seconds/.13F);
    const auto fade = [](float value, float start, float end) {
      float t = std::clamp((value-start)/(end-start),0.F,1.F);
      return t*t*(3.F-2.F*t);
    };
    constexpr float walk_speed = 1.28F, jog_speed = 2.43F, sprint_speed = 4.10F;
    if (blended_speed_ <= walk_speed+.035F) {
      return context.control_animation_mix(actor,0,1,fade(blended_speed_,.06F,1.12F),
        std::clamp(blended_speed_/walk_speed,.52F,1.07F));
    }
    if (blended_speed_ <= jog_speed+.045F) {
      const float mix=fade(blended_speed_,walk_speed,jog_speed);
      return context.control_animation_mix(actor,1,3,mix,
        std::clamp(blended_speed_/std::lerp(walk_speed,jog_speed,mix),.84F,1.16F));
    }
    const float mix=fade(blended_speed_,jog_speed,sprint_speed);
    // At steady sprint the baked plant speed and movement agree at 1x.
    return context.control_animation_mix(actor,3,4,mix,
      std::clamp(blended_speed_/std::lerp(jog_speed,sprint_speed,mix),.84F,1.16F));
  }

private:
  bool jogging_ = false;
  float blended_speed_ = 0;
};
