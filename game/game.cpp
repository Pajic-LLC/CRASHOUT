#include <algorithm>
#include <cmath>
#include <cstring>
#include <initializer_list>
#include <limits>
#include <utility>
#include <vice/runtime/module_api.hpp>
namespace {
using namespace vice::runtime::module;
constexpr EntityId id(unsigned n) {
  EntityId v{};
  v.bytes[0] = 0xc9;
  v.bytes[6] = 0x40;
  v.bytes[8] = 0x80;
  for (unsigned i = 0; i < 4; ++i)
    v.bytes[15 - i] = static_cast<std::uint8_t>(n >> (8 * i));
  return v;
}
ComponentValue &field(ComponentData &d, unsigned n) {
  for (unsigned i = 0; i < d.field_count; ++i)
    if (d.fields[i].id == n)
      return d.fields[i];
  return d.fields[0];
}
ComponentData data(unsigned type, std::initializer_list<ComponentKind> kinds) {
  ComponentData d;
  d.type = id(type);
  for (auto k : kinds) {
    auto &f = d.fields[d.field_count++];
    f.id = d.field_count;
    f.kind = k;
    if (k == ComponentKind::identifier)
      f.identifier = id(5);
  }
  return d;
}
bool schema(
    Context &c, unsigned type, const char *name,
    std::initializer_list<std::pair<const char *, ComponentKind>> fields) {
  ComponentSchema s;
  s.type = id(type);
  std::strcpy(s.name, name);
  for (auto [name, kind] : fields) {
    auto &f = s.fields[s.field_count++];
    f.id = s.field_count;
    f.kind = kind;
    std::strcpy(f.name, name);
  }
  return c.register_component_schema(s) == Result::success;
}
constexpr Vector3 driver_seat{-.35F, -.98F, -.15F};
constexpr RelationKey knows() { return {id(1), id(4100), id(3)}; }
constexpr RelationKey owns() { return {id(3), id(4101), id(2)}; }
class Crashout final : public Game {
  bool forward_ = false, back_ = false, left_ = false, right_ = false,
       brake_ = false, orbit_ = false;
  float yaw_ = 0, pitch_ = -.35F;
  bool checked(Context &c, Result r, ComponentData &session) {
    if (r == Result::success)
      return true;
    field(session, 4).integer = 1;
    c.log(LogLevel::error,
          "CRASHOUT World operation rejected; inspect SessionState.health.");
    return false;
  }
  bool fact(Context &c, unsigned kind, EntityId target, ComponentData &session,
            double amount = 0) {
    WorldEventRequest event;
    event.subject = kind == 2 ? id(2) : id(1);
    event.target = target;
    event.payload = data(4300, {ComponentKind::integer, ComponentKind::real});
    field(event.payload, 1).integer = kind;
    field(event.payload, 2).real = amount;
    if (field(session, 8).integer) {
      event.parent_count = 1;
      event.parents[0] = {
          field(session, 6).identifier, field(session, 7).identifier,
          static_cast<std::uint64_t>(field(session, 8).integer)};
    }
    EventRef ref;
    if (!checked(c, c.emit_world_event(event, ref), session))
      return false;
    field(session, 6).identifier = ref.history;
    field(session, 7).identifier = ref.id;
    field(session, 8).integer = static_cast<std::int64_t>(ref.sequence);
    return true;
  }
  bool talk(Context &c, ComponentData &session, ComponentData &condition) {
    EntitySnapshot player, contact;
    if (c.read_entity(id(1), player) != Result::success ||
        c.read_entity(id(3), contact) != Result::success)
      return false;
    if (std::hypot(player.position[0] - contact.position[0],
                   player.position[2] - contact.position[2]) > 2)
      return false;
    ComponentData relation;
    if (!checked(c, c.read_relation_component(knows(), id(4200), relation),
                 session))
      return false;
    if (!fact(c, 3, id(3), session, field(condition, 1).real))
      return false;
    field(relation, 1).real =
        std::max(0., field(relation, 1).real - field(condition, 1).real * .4);
    if (field(relation, 2).integer < std::numeric_limits<std::int64_t>::max())
      ++field(relation, 2).integer;
    if (!checked(c, c.set_relation_component(knows(), relation), session))
      return false;
    if (field(session, 5).integer < std::numeric_limits<std::int64_t>::max())
      ++field(session, 5).integer;
    return true;
  }
  void toggle(Context &c) {
    CharacterAttachmentSnapshot a;
    if (c.read_character_attachment(id(1), a) != Result::success)
      return;
    auto r = a.attached ? c.detach_character(id(1), {2, -.5F, 0}, 1, .5F)
                        : c.attach_character(id(1), id(2), driver_seat, 3);
    if (r != Result::success)
      c.log(LogLevel::info,
            "Approach the car to enter; stop and find clear ground to exit.");
  }

public:
  bool on_start(Context &c) override {
    EntitySnapshot initial_player, initial_car, initial_contact, initial_camera,
        initial_session;
    if (c.read_entity(id(1), initial_player) != Result::success ||
        c.read_entity(id(2), initial_car) != Result::success ||
        c.read_entity(id(3), initial_contact) != Result::success ||
        c.read_entity(id(4), initial_camera) != Result::success ||
        c.read_entity(id(5), initial_session) != Result::success)
      return false;
    CharacterSnapshot player_controller, contact_controller;
    VehicleSnapshot vehicle_controller;
    CharacterAttachmentSnapshot carrier;
    if (c.read_character(id(1), player_controller) != Result::success ||
        c.read_character(id(3), contact_controller) != Result::success ||
        c.read_vehicle(id(2), vehicle_controller) != Result::success ||
        c.read_character_attachment(id(1), carrier) != Result::success)
      return false;
    // Camera pose is World truth; reconstruct transient input angles on
    // restart.
    const auto &q = initial_camera.rotation;
    const float camera_yaw = std::atan2(2 * (q[3] * q[1] + q[0] * q[2]),
                                        1 - 2 * (q[0] * q[0] + q[1] * q[1]));
    yaw_ = std::remainder(camera_yaw - 3.141592654F, 6.283185308F);
    pitch_ = std::asin(std::clamp(2 * (q[3] * q[0] - q[1] * q[2]), -1.F, 1.F));
    using K = ComponentKind;
    if (!schema(c, 4000, "SessionState",
                {{"launch_count", K::integer},
                 {"phase", K::integer},
                 {"smoke_mode", K::boolean},
                 {"health", K::integer},
                 {"interactions", K::integer},
                 {"cause_history", K::identifier},
                 {"cause_id", K::identifier},
                 {"cause_sequence", K::integer}}) ||
        !schema(c, 4001, "VehicleCondition",
                {{"damage", K::real},
                 {"impacts", K::integer},
                 {"previous_x", K::real},
                 {"previous_z", K::real},
                 {"contact_latched", K::boolean}}) ||
        !schema(c, 4200, "ContactState",
                {{"trust", K::real}, {"conversations", K::integer}}) ||
        !schema(c, 4300, "FirstBlockFact",
                {{"kind", K::integer}, {"amount", K::real}}))
      return false;
    ComponentData session;
    auto result = c.read_component(id(5), id(4000), session);
    if (result == Result::no_component)
      session =
          data(4000, {K::integer, K::integer, K::boolean, K::integer,
                      K::integer, K::identifier, K::identifier, K::integer});
    else if (result != Result::success)
      return false;
    ComponentData condition;
    result = c.read_component(id(2), id(4001), condition);
    if (result == Result::no_component) {
      condition =
          data(4001, {K::real, K::integer, K::real, K::real, K::boolean});
      if (c.set_component(id(2), condition) != Result::success)
        return false;
    } else if (result != Result::success)
      return false;
    if (field(session, 1).integer < 0 ||
        field(session, 1).integer == std::numeric_limits<std::int64_t>::max() ||
        field(session, 2).integer < 0 || field(session, 2).integer > 4 ||
        field(session, 4).integer != 0 || field(session, 5).integer < 0 ||
        field(session, 8).integer < 0 || field(condition, 1).real < 0 ||
        field(condition, 1).real > 1 || field(condition, 2).integer < 0)
      return false;
    RelationInfo r;
    auto relation_result = c.read_relation(knows(), r);
    if (relation_result == Result::no_relation) {
      if (c.add_relation(knows()) != Result::success)
        return false;
      auto relation = data(4200, {K::real, K::integer});
      field(relation, 1).real = .8;
      if (c.set_relation_component(knows(), relation) != Result::success)
        return false;
    } else if (relation_result != Result::success)
      return false;
    ComponentData relationship;
    if (c.read_relation_component(knows(), id(4200), relationship) !=
            Result::success ||
        field(relationship, 1).real < 0 || field(relationship, 1).real > 1 ||
        field(relationship, 2).integer < 0)
      return false;
    relation_result = c.read_relation(owns(), r);
    if (relation_result == Result::no_relation) {
      if (c.add_relation(owns()) != Result::success)
        return false;
    } else if (relation_result != Result::success)
      return false;
    ++field(session, 1).integer;
    if (!fact(c, 1, id(5), session))
      return false;
    c.log(LogLevel::info,
          "CRASHOUT First Block: WASD/arrows move or drive, E enter/exit, F "
          "talk, Space brake. Prototype content.");
    return c.set_component(id(5), session) == Result::success;
  }
  void on_event(Context &c, const Event &e) override {
    if (e.kind == EventKind::window_focus_changed && !(e.flags & 1U))
      forward_ = back_ = left_ = right_ = brake_ = orbit_ = false;
    if (e.kind == EventKind::mouse_button && e.code == 1U)
      orbit_ = (e.flags & 1U) != 0;
    if (e.kind == EventKind::mouse_move && orbit_) {
      yaw_ += static_cast<float>(e.delta_x) * .003F;
      pitch_ = std::clamp(pitch_ + static_cast<float>(e.delta_y) * .002F, -1.1F,
                          -.1F);
    }
    if (e.kind != EventKind::key)
      return;
    const auto k = static_cast<Key>(e.code);
    bool down = (e.flags & 1U) != 0;
    if (k == Key::w || k == Key::up)
      forward_ = down;
    if (k == Key::s || k == Key::down)
      back_ = down;
    if (k == Key::a || k == Key::left)
      left_ = down;
    if (k == Key::d || k == Key::right)
      right_ = down;
    if (k == Key::space)
      brake_ = down;
    if (k == Key::e && down && !(e.flags & 2U))
      toggle(c);
    if (k == Key::f && down && !(e.flags & 2U)) {
      ComponentData session, condition;
      if (c.read_component(id(5), id(4000), session) == Result::success &&
          c.read_component(id(2), id(4001), condition) == Result::success) {
        (void)talk(c, session, condition);
        (void)c.set_component(id(5), session);
      }
    }
  }
  void on_update(Context &c, double) override {
    ComponentData session, condition;
    EntitySnapshot player, car;
    CharacterAttachmentSnapshot attachment;
    VehicleSnapshot vehicle;
    if (c.read_component(id(5), id(4000), session) != Result::success ||
        c.read_component(id(2), id(4001), condition) != Result::success ||
        c.read_entity(id(1), player) != Result::success ||
        c.read_entity(id(2), car) != Result::success ||
        c.read_character_attachment(id(1), attachment) != Result::success ||
        c.read_vehicle(id(2), vehicle) != Result::success)
      return;
    // Damage is CRASHOUT meaning applied to a real generic VICE contact, never
    // a distance trigger.
    bool touching = false;
    float closing = 0;
    EntityId hit{};
    for (auto direction : {Vector3{1, 0, 0}, Vector3{-1, 0, 0},
                           Vector3{0, 0, 1}, Vector3{0, 0, -1}}) {
      SupportSnapshot contact;
      if (c.read_body_support(id(2), contact, direction, .6F) ==
              Result::success &&
          contact.supported) {
        touching = true;
        float speed = static_cast<float>(
            -(field(condition, 3).real - contact.velocity.x) *
                contact.normal.x -
            (field(condition, 4).real - contact.velocity.z) * contact.normal.z);
        if (speed > closing) {
          closing = speed;
          hit = contact.supporting_entity;
        }
      }
    }
    if (touching && !field(condition, 5).boolean && closing > 2) {
      if (fact(c, 2, hit, session, closing)) {
        field(condition, 1).real =
            std::min(1., field(condition, 1).real + closing * .025);
        if (field(condition, 2).integer <
            std::numeric_limits<std::int64_t>::max())
          ++field(condition, 2).integer;
      }
    }
    field(condition, 5).boolean = touching ? 1 : 0;
    field(condition, 3).real = car.linear_velocity.x;
    field(condition, 4).real = car.linear_velocity.z;
    bool moving = false;
    if (field(session, 3).boolean) {
      auto &phase = field(session, 2).integer;
      if (phase == 0) {
        if (player.position[0] < -2.1) {
          checked(c, c.control_character(id(1), {2, 0, 0}), session);
          moving = true;
        } else if (checked(c, c.attach_character(id(1), id(2), driver_seat, 3),
                           session))
          phase = 1;
      } else if (phase == 1) {
        checked(c, c.control_vehicle(id(2), .7F, 0, 0), session);
        if (field(condition, 2).integer > 0)
          phase = 2;
      } else if (phase == 2) {
        checked(c, c.control_vehicle(id(2), 0, 0, 1), session);
        if (std::abs(vehicle.forward_speed) < .15F) {
          auto result = c.detach_character(id(1), {2, -.5F, 0}, 1, .5F);
          if (result == Result::success)
            phase = 3;
        }
      } else if (phase == 3) {
        double dx = 4 - player.position[0], dz = 14 - player.position[2],
               distance = std::hypot(dx, dz);
        if (distance > 1.6) {
          checked(c,
                  c.control_character(id(1),
                                      {static_cast<float>(2 * dx / distance), 0,
                                       static_cast<float>(2 * dz / distance)}),
                  session);
          moving = true;
        } else {
          checked(c, c.control_character(id(1), {}), session);
          if (talk(c, session, condition))
            phase = 4;
        }
      } else {
        checked(c, c.control_character(id(1), {}), session);
        checked(c, c.control_vehicle(id(2), 0, 0, 1), session);
      }
    } else if (attachment.attached)
      checked(c,
              c.control_vehicle(id(2), float(forward_) - float(back_),
                                float(right_) - float(left_),
                                brake_ ? 1.F : 0.F),
              session);
    else {
      float f = float(forward_) - float(back_),
            s = float(right_) - float(left_);
      moving = f != 0 || s != 0;
      const float walk_speed = 2 / std::max(1.F, std::hypot(f, s));
      checked(
          c,
          c.control_character(
              id(1), {walk_speed * (f * std::sin(yaw_) - s * std::cos(yaw_)), 0,
                      walk_speed * (f * std::cos(yaw_) + s * std::sin(yaw_))}),
          session);
    }
    checked(c,
            c.control_animation(id(1),
                                attachment.attached ? 2U
                                : moving            ? 1U
                                                    : 0U,
                                1, true, true),
            session);
    CameraPose camera;
    const auto &focus = attachment.attached ? car : player;
    camera.position[0] = focus.position[0] - 6 * std::sin(yaw_);
    camera.position[1] = focus.position[1] + 3;
    camera.position[2] = focus.position[2] - 6 * std::cos(yaw_);
    float sy = std::sin((yaw_ + 3.141592654F) * .5F),
          cy = std::cos((yaw_ + 3.141592654F) * .5F),
          sp = std::sin(pitch_ * .5F), cp = std::cos(pitch_ * .5F);
    camera.rotation[0] = cy * sp;
    camera.rotation[1] = sy * cp;
    camera.rotation[2] = -sy * sp;
    camera.rotation[3] = cy * cp;
    checked(c, c.set_camera_pose(id(4), camera), session);
    checked(c, c.set_component(id(2), condition), session);
    (void)c.set_component(id(5), session);
  }
  void on_frame(Context &, Frame &f) override {
    f.clear_color = {.3F, .57F, .72F, 1};
  }
};
} // namespace
VICE_GAME_MODULE(Crashout)
