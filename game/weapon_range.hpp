#pragma once

class WeaponRange {
  using EventType = vice::runtime::WeaponEvent;
  using State = vice::runtime::WeaponState;
  using Phase = vice::runtime::WeaponPhase;

  static constexpr auto owner_ = id(0x4d471);
  static constexpr auto component_ = id(0x4d470);
  static constexpr double tick_seconds_ = 1.0 / 60.0;
  static constexpr vice::runtime::WeaponConfig config_{
      .capacity = 8, .recovery_ticks = 10, .reload_ticks = 90,
      .mode = vice::runtime::WeaponTriggerMode::continuous};

  ComponentData fields_;
  State state_{};
  double remainder_ = 0;
  bool enabled_ = false;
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
    enabled_ = vice::runtime::valid_weapon_state(config_, state_) && store(context);
    if (enabled_)
      context.log(LogLevel::info, "Weapon range enabled. Hold J to fire, H to reload.");
    return enabled_;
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

  void update(Context &context, double seconds) {
    if (!enabled_ || !std::isfinite(seconds)) return;
    remainder_ += std::clamp(seconds, 0.0, .25);
    if (remainder_ < tick_seconds_) return;
    const State previous = state_;
    const char *message = nullptr;
    while (remainder_ >= tick_seconds_) {
      remainder_ -= tick_seconds_;
      const bool trigger = std::exchange(tap_, false) || trigger_;
      const auto event = vice::runtime::step_weapon(
          config_, state_, {.trigger = trigger, .reload_pressed = reload_});
      if (state_.phase != Phase::recovery)
        reload_ = false;
      switch (event) {
      case EventType::fired: count(6); message = "Fired"; break;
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
