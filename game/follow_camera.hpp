#pragma once

class FollowCamera {
public:
  float heading() const { return desired_yaw_; }

  void restore(Context &context, EntityId camera, const EntitySnapshot &view,
               const EntitySnapshot &focus) {
    const auto &q = view.rotation;
    float view_yaw = std::atan2(2 * (q[3]*q[1]+q[0]*q[2]),
                                1-2*(q[1]*q[1]+q[2]*q[2]));
    yaw_ = desired_yaw_ = std::remainder(view_yaw - pi, 2*pi);
    distance_ = std::clamp(static_cast<float>(std::hypot(
      view.position[0]-focus.position[0], view.position[2]-focus.position[2])), 2.4F, 4.5F);
    context.read_camera_lens(camera, lens_);
    fov_ = lens_.vertical_fov_radians;
  }

  void orbit(float yaw, float pitch) {
    desired_yaw_ = std::remainder(desired_yaw_+yaw, 2*pi);
    desired_pitch_ = std::clamp(desired_pitch_+pitch, -.48F, .12F);
  }

  void zoom() {
    inspection_ = Inspect::off;
    distance_ = distance_ > 3.35F ? 2.7F : distance_ > 2.9F ? 4.15F : 3.15F;
  }

  void shoulder() { shoulder_ = -shoulder_; }

  void change_fov(float radians) {
    fov_ = std::clamp(fov_+radians, .74F, 1.22F);
  }

  void inspect(const EntitySnapshot &actor, bool feet) {
    auto next = feet ? Inspect::feet : Inspect::face;
    if (inspection_ == next) {
      inspection_ = Inspect::off;
      desired_yaw_ = saved_yaw_;
      return;
    }
    if (inspection_ == Inspect::off) saved_yaw_ = desired_yaw_;
    inspection_ = next;
    const auto &q = actor.rotation;
    desired_yaw_ = std::atan2(2*(q[3]*q[1]+q[0]*q[2]),
                              1-2*(q[1]*q[1]+q[2]*q[2])) + pi;
  }

  Result update(Context &context, EntityId camera, EntityId target,
                const EntitySnapshot &focus, bool driving, float seconds) {
    if (driving && !was_driving_) {
      inspection_ = Inspect::off;
      const auto &q = focus.rotation;
      desired_yaw_ = std::atan2(2*(q[3]*q[1]+q[0]*q[2]),
                                1-2*(q[1]*q[1]+q[2]*q[2]));
    }
    const bool inspect = !driving && inspection_ != Inspect::off;
    const bool feet = inspect && inspection_ == Inspect::feet;
    yaw_ += std::remainder(desired_yaw_-yaw_, 2*pi)*damp(seconds, .135F);
    pitch_ += ((inspect ? -.06F : desired_pitch_)-pitch_)*damp(seconds, .15F);
    const float rise = feet ? .22F : inspect ? 1.64F : driving ? .90F : 1.13F;
    const float radius = feet ? .95F : inspect ? 1.05F : distance_+(driving ? 1.45F : 0.F);
    const float side = inspect || driving ? 0.F : .64F*shoulder_;
    const Point pivot{focus.position[0], focus.position[1]+rise, focus.position[2]};
    if (!initialized_ || driving != was_driving_) {
      tracked_ = pivot;
      arm_ = radius;
      initialized_ = true;
    }
    was_driving_ = driving;
    const auto offset = pivot-tracked_;
    tracked_ += offset*damp(seconds, inspect ? .08F : .115F);
    shoulder_offset_ += (side-shoulder_offset_)*damp(seconds, .19F);
    const float sin_yaw = std::sin(yaw_), cos_yaw = std::cos(yaw_);
    const Point direction{-sin_yaw, -std::tan(pitch_), -cos_yaw};
    const Point lateral{-cos_yaw, 0, sin_yaw};
    const Point desired = direction*radius + lateral*shoulder_offset_;
    const float length = static_cast<float>(desired.length());
    const Point unit = desired*(1/length);
    float available = length;
    for (float lane : {-.13F, 0.F, .13F}) {
      // Cast just outside the capsule and its small physical accessories.
      const auto origin = pivot + unit*.34 + lateral*lane;
      SolidRayQuery query;
      query.region = focus.region;
      query.origin[0] = origin.x;
      query.origin[1] = origin.y;
      query.origin[2] = origin.z;
      query.direction = {float(unit.x), float(unit.y), float(unit.z)};
      query.max_distance = length-.34F;
      query.excluded = target;
      SolidRaySnapshot hit;
      if (context.raycast_solid(query, hit) == Result::success && hit.hit)
        available = std::min(available, std::max(.35F, hit.distance+.18F));
    }
    arm_ = available < arm_ ? available : arm_+(available-arm_)*damp(seconds,.21F);
    const Point eye = tracked_ + unit*arm_;
    const Point aim = tracked_ + lateral*(shoulder_offset_*.74);
    const Point look = aim-eye;
    const float angle = static_cast<float>(std::atan2(look.x,look.z)) + pi;
    const float tilt = static_cast<float>(std::atan2(look.y,std::hypot(look.x,look.z)));
    const float sy = std::sin(angle*.5F), cy = std::cos(angle*.5F);
    const float sp = std::sin(tilt*.5F), cp = std::cos(tilt*.5F);
    const CameraPose pose{sizeof(CameraPose),{eye.x,eye.y,eye.z},
                          {cy*sp,sy*cp,-sy*sp,cy*cp}};
    const float target_fov = fov_ + (driving ? .09F : 0.F);
    if (std::abs(lens_.vertical_fov_radians - target_fov) > .0005F) {
      lens_.vertical_fov_radians += (target_fov-lens_.vertical_fov_radians)*damp(seconds,.16F);
      if (const auto result = context.set_camera_lens(camera,lens_); result != Result::success)
        return result;
    }
    return context.set_camera_pose(camera,pose);
  }

private:
  struct Point {
    double x, y, z;
    Point operator+(Point value) const { return {x+value.x,y+value.y,z+value.z}; }
    Point operator-(Point value) const { return {x-value.x,y-value.y,z-value.z}; }
    Point operator*(double value) const { return {x*value,y*value,z*value}; }
    void operator+=(Point value) { *this = *this + value; }
    double length() const { return std::hypot(x,y,z); }
  };

  static float damp(float seconds, float time_constant) {
    return -std::expm1(-seconds/time_constant);
  }

  enum class Inspect { off, face, feet };
  static constexpr float pi = 3.14159265358979323846F;
  CameraLens lens_;
  Point tracked_{};
  float yaw_ = 0, desired_yaw_ = 0, saved_yaw_ = 0;
  float pitch_ = -.094F, desired_pitch_ = -.094F;
  float distance_ = 3.15F, arm_ = 3.15F, shoulder_offset_ = .64F;
  float shoulder_ = 1.F, fov_ = .98F;
  Inspect inspection_ = Inspect::off;
  bool initialized_ = false, was_driving_ = false;
};
