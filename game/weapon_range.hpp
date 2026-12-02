#pragma once

class WeaponRange {
  using EventType = vice::runtime::WeaponEvent;
  using State = vice::runtime::WeaponState;
  using Phase = vice::runtime::WeaponPhase;

  static constexpr auto owner_ = id(0x4d471);
  static constexpr auto component_ = id(0x4d470);
  static constexpr auto target_ = id(0x4d472);
  static constexpr auto target_component_ = id(0x4d473);
  static constexpr auto indicator_ = id(0x4d474);
  static constexpr auto shell_ = id(0x4d485);
  static constexpr auto fittings_ = id(0x4d486);
  static constexpr auto arms_ = id(0x4d488);
  static constexpr double tick_seconds_ = 1.0 / 60.0;
  static constexpr vice::runtime::WeaponConfig config_{
      .capacity = 8, .recovery_ticks = 10, .reload_ticks = 90,
      .mode = vice::runtime::WeaponTriggerMode::continuous};

  ComponentData fields_;
  ComponentData target_fields_;
  State state_{};
  double remainder_ = 0;
  bool enabled_ = false;
  bool has_model_ = false;
  bool has_arms_ = false;
  bool model_active_ = false;
  bool trigger_ = false;
  bool tap_ = false;
  bool reload_ = false;

  static bool fits_u32(std::int64_t value) {
    return value >= 0 && value <= std::numeric_limits<std::uint32_t>::max();
  }

  void count(unsigned key) {
    auto &value = field(fields_, key).integer;
    if (value < std::numeric_limits<std::int64_t>::max())
      ++value;
  }

  bool store(Context &context) {
    field(fields_, 1).integer = state_.loaded;
    field(fields_, 2).integer = state_.reserve;
    field(fields_, 3).integer = static_cast<std::uint8_t>(state_.phase);
    field(fields_, 4).integer = state_.ticks_remaining;
    field(fields_, 5).boolean = state_.trigger_held;
    return context.set_component(owner_, fields_) == Result::success;
  }

  const char *impact(Context &context, const CameraPose &camera, Vector3 direction,
                     std::uint64_t region) {
    vice::runtime::module::SolidRaySnapshot hit;
    const vice::runtime::module::SolidRayQuery ray{
        .region = region,
        .origin = {camera.position[0], camera.position[1], camera.position[2]},
        .direction = direction, .max_distance = 24.F,
    };
    if (context.raycast_solid(ray, hit) != Result::success) return "Fired. Query unavailable";
    if (!hit.hit) return "Fired. Miss";
    if (!same_entity(hit.entity, target_)) return "Fired. Blocked by a solid body";
    auto &hits = field(target_fields_, 1).integer;
    if (hits < std::numeric_limits<std::int64_t>::max())
      ++hits;
    if (context.set_component(target_, target_fields_) != Result::success)
      return "Fired. Could not record target hit";
    const RenderMeshPose marker{
        .position = {hit.point[0] + .016 * hit.normal.x, hit.point[1] + .016 * hit.normal.y,
                     hit.point[2] + .016 * hit.normal.z},
    };
    if (context.set_render_mesh_pose(indicator_, marker) != Result::success)
      context.log(LogLevel::error, "Could not place the impact indicator.");
    return "Fired. Target hit";
  }

public:
  bool start(Context &context) {
    EntitySnapshot range;
    const auto available = context.read_entity(owner_, range);
    if (available == Result::not_found)
      return true;
    if (available != Result::success ||
        context.read_component(owner_, component_, fields_) != Result::success)
      return false;
    const auto loaded = field(fields_, 1).integer;
    const auto reserve = field(fields_, 2).integer;
    const auto phase = field(fields_, 3).integer;
    const auto ticks = field(fields_, 4).integer;
    if (!fits_u32(loaded) || !fits_u32(reserve) || !fits_u32(ticks) ||
        phase < 0 || phase > static_cast<std::uint8_t>(Phase::reloading) ||
        field(fields_, 6).integer < 0 || field(fields_, 7).integer < 0 ||
        field(fields_, 8).integer < 0)
      return false;
    state_ = State{
        .loaded = static_cast<std::uint32_t>(loaded),
        .reserve = static_cast<std::uint32_t>(reserve),
        .ticks_remaining = static_cast<std::uint32_t>(ticks),
        .phase = static_cast<Phase>(phase),
    };
    // Input belongs to the active window. A restored checkpoint never holds a key.
    // A range snapshot from before targets were added can still resume its
    // ammunition state, while newly authored ranges validate their target.
    EntitySnapshot target;
    const auto target_available = context.read_entity(target_, target);
    if (target_available != Result::not_found &&
        (target_available != Result::success ||
         context.read_component(target_, target_component_, target_fields_) != Result::success ||
         field(target_fields_, 1).integer < 0)) return false;
    EntitySnapshot shell, fittings, arms;
    const auto shell_status = context.read_entity(shell_, shell);
    const auto fittings_status = context.read_entity(fittings_, fittings);
    has_model_ = shell_status == Result::success && fittings_status == Result::success;
    if (!has_model_ && (shell_status != Result::not_found || fittings_status != Result::not_found))
      return false;
    const auto arms_status = context.read_entity(arms_, arms);
    has_arms_ = arms_status == Result::success;
    if ((has_arms_ && !has_model_) ||
        (!has_arms_ && arms_status != Result::not_found)) return false;
    model_active_ = has_model_ && shell.position[1] > -2.0;
    enabled_ = vice::runtime::valid_weapon_state(config_, state_) && store(context);
    if (enabled_)
      context.log(LogLevel::info, "Weapon range enabled. Orbit to aim. Hold J to fire, H to reload.");
    return enabled_;
  }

  [[nodiscard]] bool enabled() const { return enabled_; }

  void present(Context &context, const CameraPose &camera, Quaternion look, bool visible) {
    if (!has_model_ || (!visible && !model_active_)) return;
    RenderMeshPose pose{.position = {-5, -3, 0}};
    if (visible) {
      const float recovery = state_.phase == Phase::recovery ?
          static_cast<float>(state_.ticks_remaining) / config_.recovery_ticks : 0.F;
      const float reload_progress = state_.phase == Phase::reloading ?
          1.F - static_cast<float>(state_.ticks_remaining) / config_.reload_ticks : 0.F;
      const float recoil = recovery * recovery;
      const float dip = std::sin(reload_progress * half_turn);
      const auto offset = rotate(look, {.247F, -.212F - .156F * dip, -.461F + .041F * recoil});
      const float pitch = .061F * recoil - .16F * dip;
      const Quaternion lean{std::sin(pitch), 0, 0, std::cos(pitch)};
      const auto rotation = multiply(multiply(look, lean), {0, 1, 0, 0});
      pose.position[0] = camera.position[0] + offset.x;
      pose.position[1] = camera.position[1] + offset.y;
      pose.position[2] = camera.position[2] + offset.z;
      pose.rotation[0] = rotation.x;
      pose.rotation[1] = rotation.y;
      pose.rotation[2] = rotation.z;
      pose.rotation[3] = rotation.w;
    }
    const auto shell = context.set_render_mesh_pose(shell_, pose);
    const auto fittings = context.set_render_mesh_pose(fittings_, pose);
    const auto arms = has_arms_ ? context.set_render_mesh_pose(arms_, pose) : Result::success;
    if (shell != Result::success || fittings != Result::success || arms != Result::success) {
      context.log(LogLevel::error, "Could not update the range carbine presentation.");
      has_model_ = false;
    }
    model_active_ = visible;
  }

  void input(const Event &event) {
    if (!enabled_) return;
    if (event.kind == EventKind::window_focus_changed && !(event.flags & 1U))
      trigger_ = tap_ = reload_ = false;
    if (event.kind != EventKind::key) return;
    const bool down = (event.flags & 1U) != 0;
    const bool press = down && !(event.flags & 2U);
    const auto key = static_cast<Key>(event.code);
    if (key == Key::j) {
      tap_ |= press && !trigger_;
      trigger_ = down;
    }
    if (key == Key::h && press)
      reload_ = true;
  }

  void update(Context &context, double seconds, const CameraPose &camera,
              Vector3 direction, std::uint64_t region, bool can_fire) {
    if (!enabled_ || !std::isfinite(seconds)) return;
    remainder_ += std::clamp(seconds, 0.0, .25);
    if (remainder_ < tick_seconds_) return;
    const State previous = state_;
    const char *message = nullptr;
    while (remainder_ >= tick_seconds_) {
      remainder_ -= tick_seconds_;
      const bool trigger = (std::exchange(tap_, false) || trigger_) && can_fire;
      const auto event = vice::runtime::step_weapon(
          config_, state_, {.trigger = trigger, .reload_pressed = reload_});
      if (state_.phase != Phase::recovery)
        reload_ = false;
      switch (event) {
      case EventType::fired: count(6); message = impact(context, camera, direction, region); break;
      case EventType::reload_finished: count(7); message = "Reloaded"; break;
      case EventType::empty: count(8); message = "Empty"; break;
      case EventType::reload_started: message = "Reloading"; break;
      case EventType::none: break;
      }
    }
    if (!message && state_.loaded == previous.loaded &&
        state_.reserve == previous.reserve && state_.phase == previous.phase &&
        state_.ticks_remaining == previous.ticks_remaining &&
        state_.trigger_held == previous.trigger_held)
      return;
    if (!store(context)) {
      context.log(LogLevel::error, "Could not save the weapon range state.");
      enabled_ = false;
      return;
    }
    if (message) {
      char text[96];
      std::snprintf(text, sizeof(text), "Weapon range: %s. Loaded %u, reserve %u.",
                    message, state_.loaded, state_.reserve);
      context.log(LogLevel::info, text);
    }
  }
};
