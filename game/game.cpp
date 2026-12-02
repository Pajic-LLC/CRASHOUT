#include <algorithm>
#include <cmath>
#include <cstdio>
#include <source_location>
#include <cstring>
#include <initializer_list>
#include <limits>
#include <utility>
#include <vice/runtime/module_api.hpp>
#include <vice/runtime/weapon_simulation.hpp>
namespace {
using namespace vice::runtime::module;
#include "foot_bindings.hpp"
#include "secondary_bindings.hpp"
#include "steering_geometry.hpp"
constexpr EntityId id(unsigned n) {
  EntityId v{};
  v.bytes[0] = 0xc9;
  v.bytes[6] = 0x40;
  v.bytes[8] = 0x80;
  for (unsigned i = 0; i < 4; ++i)
    v.bytes[15 - i] = static_cast<std::uint8_t>(n >> (8 * i));
  return v;
}
bool same_entity(EntityId a,EntityId b) {return std::memcmp(a.bytes,b.bytes,16)==0;}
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
constexpr Vector3 driver_seat{.35F, -.64F, -.15F};
constexpr Vector3 driver_eye{.35F, .70F, -.125F};
// The cockpit eye sits inside the driver model. Place the view's near plane
// in front of the driver's face while retaining the wheel and cabin.
constexpr float cockpit_near_plane = .20F;
constexpr float previous_cockpit_near_plane = .024F;
constexpr float cockpit_fov = 1.11701072F;
constexpr float cockpit_yaw_limit = 1.12F;
constexpr float cockpit_pitch_down = -.78F;
constexpr float cockpit_pitch_up = .32F;
constexpr float half_turn = 3.141592654F;
constexpr RelationKey knows() { return {id(1), id(4100), id(3)}; }
constexpr RelationKey owns() { return {id(3), id(4101), id(2)}; }
constexpr EntityId rain_volume = id(0x4d460);
Quaternion multiply(Quaternion a,Quaternion b) {return {a.w*b.x+a.x*b.w+a.y*b.z-a.z*b.y,a.w*b.y-a.x*b.z+a.y*b.w+a.z*b.x,a.w*b.z+a.x*b.y-a.y*b.x+a.z*b.w,a.w*b.w-a.x*b.x-a.y*b.y-a.z*b.z};}
Vector3 rotate(Quaternion q,Vector3 v) {auto p=multiply(multiply(q,{v.x,v.y,v.z,0}),{-q.x,-q.y,-q.z,q.w});return {p.x,p.y,p.z};}
#include "weapon_range.hpp"
class Crashout final : public Game {
  WeaponRange weapon_range_;
  bool forward_ = false, back_ = false, left_ = false, right_ = false,
       brake_ = false, orbit_ = false;
  float yaw_ = 0, pitch_ = -.35F, camera_distance_ = 6;
  bool cockpit_ = false, cockpit_lens_active_ = false;
  bool has_steering_wheel_ = false;
  bool has_rain_volume_ = false;
  double rain_phase_ = 0.0;
  RenderMeshPose rain_pose_;
  float displayed_steering_ = 0;
  float cockpit_yaw_ = 0, cockpit_pitch_ = -.28F;
  CameraLens chase_lens_{.far_plane = 220.F};
  bool checked(Context &c, Result r, ComponentData &session, std::source_location site=std::source_location::current()) {
    if (r == Result::success)
      return true;
    field(session, 4).integer = 1;
    char message[160];std::snprintf(message,sizeof(message),"CRASHOUT World operation rejected: result=%u game.cpp:%u",static_cast<unsigned>(r),site.line());
    c.log(LogLevel::error,message);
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
    EntitySnapshot wheel;
    has_steering_wheel_ = c.read_entity(id(30100), wheel) == Result::success;
    EntitySnapshot rain;
    has_rain_volume_ = c.read_entity(rain_volume, rain) == Result::success;
    if (has_rain_volume_) {
      std::copy_n(rain.position, 3, rain_pose_.position);
      const double phase = std::atan2(rain.rotation[1], rain.rotation[3]) / half_turn;
      rain_phase_ = phase - std::floor(phase);
    }
    displayed_steering_ = carrier.attached ? vehicle_controller.steering : 0.F;
    // Camera pose is World truth; reconstruct transient input angles on
    // restart.
    CameraLens lens;
    if (c.read_camera_lens(id(4), lens) != Result::success)
      return false;
    cockpit_lens_active_ = lens.near_plane == cockpit_near_plane &&
                           lens.vertical_fov_radians == cockpit_fov;
    const bool previous_cockpit_lens = lens.near_plane == previous_cockpit_near_plane &&
                                       lens.vertical_fov_radians == cockpit_fov;
    cockpit_ = (cockpit_lens_active_ || previous_cockpit_lens) &&
               carrier.attached && same_entity(carrier.carrier, id(2));
    const auto &rotation = initial_camera.rotation;
    Quaternion look{rotation[0], rotation[1], rotation[2], rotation[3]};
    if (cockpit_) {
      const auto &q = initial_car.rotation;
      look = multiply({-q[0], -q[1], -q[2], q[3]}, look);
    }
    const float camera_yaw = std::atan2(2 * (look.w * look.y + look.x * look.z),
                                        1 - 2 * (look.x * look.x + look.y * look.y));
    const float look_yaw = std::remainder(camera_yaw - half_turn, 2 * half_turn);
    const float look_pitch = std::asin(std::clamp(2 * (look.w * look.x - look.y * look.z), -1.F, 1.F));
    if (cockpit_) {
      cockpit_yaw_ = std::clamp(look_yaw, -cockpit_yaw_limit, cockpit_yaw_limit);
      cockpit_pitch_ = std::clamp(look_pitch, cockpit_pitch_down, cockpit_pitch_up);
    } else if (!cockpit_lens_active_) {
      chase_lens_ = lens;
      yaw_ = look_yaw;
      pitch_ = look_pitch;
      const auto &focus = carrier.attached ? initial_car : initial_player;
      camera_distance_ = static_cast<float>(std::clamp(
          std::hypot(initial_camera.position[0] - focus.position[0],
                     initial_camera.position[2] - focus.position[2]), .8, 9.));
    }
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
          "talk, Space brake, B cockpit.");
    if (c.set_component(id(5), session) != Result::success || !weapon_range_.start(c))
      return false;
    if (weapon_range_.enabled() && field(session, 1).integer == 1)
      pitch_ = 0;
    return true;
  }
  void on_event(Context &c, const Event &e) override {
    weapon_range_.input(e);
    if (e.kind == EventKind::window_focus_changed && !(e.flags & 1U))
      forward_ = back_ = left_ = right_ = brake_ = orbit_ = false;
    if (e.kind == EventKind::mouse_button && e.code == 1U)
      orbit_ = (e.flags & 1U) != 0;
    if (e.kind == EventKind::mouse_move && orbit_) {
      if (cockpit_) {
        cockpit_yaw_ = std::clamp(cockpit_yaw_ - static_cast<float>(e.delta_x) * .003F,
                                  -cockpit_yaw_limit, cockpit_yaw_limit);
        cockpit_pitch_ = std::clamp(cockpit_pitch_ - static_cast<float>(e.delta_y) * .002F,
                                    cockpit_pitch_down, cockpit_pitch_up);
      } else {
        yaw_ += static_cast<float>(e.delta_x) * .003F;
        const float upper_pitch = weapon_range_.enabled() ? .40F : -.10F;
        pitch_ = std::clamp(pitch_ + static_cast<float>(e.delta_y) * .002F, -1.1F, upper_pitch);
      }
    }
    if (e.kind != EventKind::key)
      return;
    const auto k = static_cast<Key>(e.code);
    bool down = (e.flags & 1U) != 0;
    if(down && !(e.flags & 2U)) {
      if (k == Key::b) {
        CharacterAttachmentSnapshot carrier;
        if (c.read_character_attachment(id(1), carrier) == Result::success &&
            carrier.attached && same_entity(carrier.carrier, id(2))) {
          cockpit_ = !cockpit_;
        }
      }
      if (k == Key::q || k == Key::r) {
        const float angle = k == Key::q ? -.26179939F : .26179939F;
        if (cockpit_) cockpit_yaw_ = std::clamp(cockpit_yaw_ - angle, -cockpit_yaw_limit, cockpit_yaw_limit);
        else yaw_ += angle;
      }
      if (k == Key::c) {
        cockpit_ = false;
        camera_distance_ = camera_distance_ > 4 ? 3.F : 6.F;
      }
      if(k==Key::v || k==Key::n) {
        cockpit_ = false;
        EntitySnapshot actor;
        if(c.read_entity(id(1),actor)==Result::success) {
          const auto &q=actor.rotation;
          yaw_=std::atan2(2*(q[3]*q[1]+q[0]*q[2]),1-2*(q[1]*q[1]+q[2]*q[2]))+3.141592654F;
          camera_distance_=k==Key::n ? .85F : (camera_distance_<2 ? 3.F:1.05F);pitch_=-.10F;
        }
      }
    }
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
  void on_update(Context &c, double seconds) override {
    if (has_rain_volume_) {
      // The presentation-only volume uses its yaw to carry a four-second
      // phase through the existing material transform and World checkpoint.
      const double phase = rain_phase_ + std::clamp(seconds, 0.0, 0.25) / 4.0;
      rain_phase_ = phase - std::floor(phase);
      rain_pose_.rotation[1] = static_cast<float>(std::sin(rain_phase_ * half_turn));
      rain_pose_.rotation[3] = static_cast<float>(std::cos(rain_phase_ * half_turn));
      if (c.set_render_mesh_pose(rain_volume, rain_pose_) != Result::success) {
        has_rain_volume_ = false;
        c.log(LogLevel::error, "Could not advance the First Block rain volume.");
      }
    }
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
          contact.supported && !same_entity(contact.supporting_entity,id(620))) {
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

    CharacterSnapshot locomotion;
    if(c.read_character(id(1),locomotion)!=Result::success) return;
    const float dt=static_cast<float>(std::clamp(seconds,0.,.25));
    const auto walk=[&](Vector3 desired) {
      // Accelerate from authoritative measured velocity, including external contacts.
      Vector3 v{locomotion.velocity.x-locomotion.ground_velocity.x,0,locomotion.velocity.z-locomotion.ground_velocity.z};
      const float dx=desired.x-v.x,dz=desired.z-v.z,d=std::hypot(dx,dz);
      const float acceleration=std::hypot(desired.x,desired.z)>.05F ? 3.5F:5.F;
      const float f=d>0 ? std::min(1.F,acceleration*dt/d):0;
      return c.control_character(id(1),{v.x+dx*f,0,v.z+dz*f});
    };
    if (field(session, 3).boolean) {
      auto &phase = field(session, 2).integer;
      if (phase == 0) {
        if (player.position[0] < -2.1) {
          checked(c, walk({1.6F, 0, 0}), session);

        } else if (checked(c, c.attach_character(id(1), id(2), driver_seat, 3), session)) {
          phase = 1;
          on_event(c, Event{.kind = EventKind::key, .code = static_cast<std::uint32_t>(Key::b), .flags = 1U});
          checked(c, c.read_character_attachment(id(1), attachment), session);
        }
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
                  walk({static_cast<float>(1.6 * dx / distance), 0,
                          static_cast<float>(1.6 * dz / distance)}),
                  session);

        } else {
          checked(c, walk({}), session);
          if (talk(c, session, condition))
            phase = 4;
        }
      } else {
        checked(c, walk({}), session);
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

      const float walk_speed = 1.6F / std::max(1.F, std::hypot(f, s));
      checked(
          c,
          walk({walk_speed * (f * std::sin(yaw_) - s * std::cos(yaw_)), 0,
                walk_speed * (f * std::cos(yaw_) + s * std::sin(yaw_))}),
          session);
    }
    const float actual_speed=std::hypot(locomotion.velocity.x,locomotion.velocity.z);
    const float steering_target = attachment.attached ? vehicle.steering : 0.F;
    displayed_steering_ += (steering_target - displayed_steering_) * -std::expm1(-14.F * dt);
    if (has_steering_wheel_) {
      const Quaternion chassis{car.rotation[0], car.rotation[1], car.rotation[2], car.rotation[3]};
      const float half_angle = -.5F * steering_travel * displayed_steering_;
      const float sine = std::sin(half_angle);
      const Quaternion turn{steering_axis.x * sine, steering_axis.y * sine,
                            steering_axis.z * sine, std::cos(half_angle)};
      const auto rotation = multiply(chassis, turn);
      const auto pivot = rotate(chassis, steering_pivot);
      const RenderMeshPose wheel{
        .position = {car.position[0] + pivot.x, car.position[1] + pivot.y, car.position[2] + pivot.z},
        .rotation = {rotation.x, rotation.y, rotation.z, rotation.w},
      };
      checked(c, c.set_render_mesh_pose(id(30100), wheel), session);
    }
    if (attachment.attached) {
      if (has_steering_wheel_ && std::abs(displayed_steering_) > .001F) {
        const bool left = displayed_steering_ < 0.F;
        const unsigned full_pose = left ? 3 : 4;
        const unsigned half_pose = left ? 5 : 6;
        const float travel = std::min(std::abs(displayed_steering_), 1.F);
        // Sample a fitted pose halfway around the rim to limit hand drift between keys.
        const bool first_half = travel <= .5F;
        checked(c, c.control_animation_mix(id(1), first_half ? 2U : half_pose,
                    first_half ? half_pose : full_pose, first_half ? travel * 2.F : travel * 2.F - 1.F), session);
      } else {
        checked(c, c.control_animation(id(1), 2, 1, true, true), session);
      }
    } else {
      const float weight=std::clamp(actual_speed/.7F,0.F,1.F);
      checked(c,c.control_animation_mix(id(1),0,1,weight,std::clamp(actual_speed/walk_reference_speed_mps,.35F,1.8F)),session);
      if(actual_speed>.08F) {
        const auto &q=player.rotation;
        const float current=std::atan2(2*(q[3]*q[1]+q[0]*q[2]),1-2*(q[1]*q[1]+q[2]*q[2]));
        const float target=std::atan2(locomotion.velocity.x,locomotion.velocity.z);
        const float angle=current+std::clamp(std::remainder(target-current,6.283185308F),-4.5F*dt,4.5F*dt);
        checked(c,c.set_character_facing(id(1),{0,std::sin(angle/2),0,std::cos(angle/2)}),session);
      }
    }
    // A first-order target gain must use the actual simulation interval.
    // Fixed 30/40 gains overshoot when a native frame takes longer than 50 ms.
    const float anchor_step=static_cast<float>(std::clamp(seconds,1.0/240.0,.25));
    const float foot_gain=-std::expm1(-30.F*anchor_step)/anchor_step;
    const float secondary_gain=-std::expm1(-40.F*anchor_step)/anchor_step;
    // Servo only the invisible forefoot anchors. The heel/sole has its own contact and inertia.
    for(unsigned i=0;i<2;++i) {
      RigNodeSnapshot foot;EntitySnapshot anchor;
      if(c.read_rig_node(id(1),foot_nodes[i],foot,false)!=Result::success || c.read_entity(id(600+i*3),anchor)!=Result::success) continue;
      Quaternion q{foot.rotation[0],foot.rotation[1],foot.rotation[2],foot.rotation[3]};
      const auto off=rotate(q,offsets[i]);const auto target=multiply(q,corrections[i]);
      Quaternion current{anchor.rotation[0],anchor.rotation[1],anchor.rotation[2],anchor.rotation[3]};
      auto error=multiply(target,{-current.x,-current.y,-current.z,current.w});
      if(error.w<0) error={-error.x,-error.y,-error.z,-error.w};
      const float length=std::hypot(std::hypot(error.x,error.y),error.z);
      const float gain=length>.00001F ? std::min(12.F,2*std::atan2(length,error.w)*foot_gain)/length:0;
      Vector3 velocity{static_cast<float>((foot.position[0]+off.x-anchor.position[0])*foot_gain),static_cast<float>((foot.position[1]+off.y-anchor.position[1])*foot_gain),static_cast<float>((foot.position[2]+off.z-anchor.position[2])*foot_gain)};
      const float speed=std::hypot(std::hypot(velocity.x,velocity.y),velocity.z);
      if(speed>8) {velocity.x*=8/speed;velocity.y*=8/speed;velocity.z*=8/speed;}
      checked(c,c.set_body_velocity(id(600+i*3),velocity,{error.x*gain,error.y*gain,error.z*gain}),session);
    }
    // Only suspension anchors follow authored intent. The solver supplies the
    // secondary pose/inertia; physical_rig feeds that pose back to presentation.
    for(const auto &binding:secondary_anchors) {
      RigNodeSnapshot reference;EntitySnapshot anchor;
      if(c.read_rig_node(id(1),binding.node,reference,false)!=Result::success || c.read_entity(id(binding.entity),anchor)!=Result::success) continue;
      Quaternion q{reference.rotation[0],reference.rotation[1],reference.rotation[2],reference.rotation[3]};
      const auto off=rotate(q,binding.offset);const auto target=multiply(q,binding.correction);
      Quaternion current{anchor.rotation[0],anchor.rotation[1],anchor.rotation[2],anchor.rotation[3]};
      auto error=multiply(target,{-current.x,-current.y,-current.z,current.w});
      if(error.w<0)error={-error.x,-error.y,-error.z,-error.w};
      const float length=std::hypot(std::hypot(error.x,error.y),error.z);
      const float gain=length>.00001F?std::min(16.F,2*std::atan2(length,error.w)*secondary_gain)/length:0;
      Vector3 velocity{static_cast<float>((reference.position[0]+off.x-anchor.position[0])*secondary_gain),static_cast<float>((reference.position[1]+off.y-anchor.position[1])*secondary_gain),static_cast<float>((reference.position[2]+off.z-anchor.position[2])*secondary_gain)};
      const float speed=std::hypot(std::hypot(velocity.x,velocity.y),velocity.z);
      if(speed>12){velocity.x*=12/speed;velocity.y*=12/speed;velocity.z*=12/speed;}
      checked(c,c.set_body_velocity(id(binding.entity),velocity,{error.x*gain,error.y*gain,error.z*gain}),session);
    }
    CameraPose camera;
    if (!attachment.attached || !same_entity(attachment.carrier, id(2))) cockpit_ = false;
    if (cockpit_lens_active_ != cockpit_) {
      auto lens = chase_lens_;
      if (cockpit_) {
        lens.vertical_fov_radians = cockpit_fov;
        lens.near_plane = cockpit_near_plane;
      }
      if (checked(c, c.set_camera_lens(id(4), lens), session))
        cockpit_lens_active_ = cockpit_;
    }
    const float yaw = cockpit_ ? cockpit_yaw_ : yaw_;
    const float pitch = cockpit_ ? cockpit_pitch_ : pitch_;
    const float sy = std::sin((yaw + half_turn) * .5F);
    const float cy = std::cos((yaw + half_turn) * .5F);
    const float sp = std::sin(pitch * .5F), cp = std::cos(pitch * .5F);
    Quaternion look{cy * sp, sy * cp, -sy * sp, cy * cp};
    if (cockpit_) {
      const Quaternion chassis{car.rotation[0], car.rotation[1], car.rotation[2], car.rotation[3]};
      const auto eye = rotate(chassis, driver_eye);
      camera.position[0] = car.position[0] + eye.x;
      camera.position[1] = car.position[1] + eye.y;
      camera.position[2] = car.position[2] + eye.z;
      look = multiply(chassis, look);
    } else if (weapon_range_.enabled() && !attachment.attached) {
      const auto view = rotate(look, {0, 0, -1});
      camera.position[0] = player.position[0] + view.x * .29;
      camera.position[1] = player.position[1] + 1.58 + view.y * .29;
      camera.position[2] = player.position[2] + view.z * .29;
    } else {
      const auto &focus = attachment.attached ? car : player;
      const float height = camera_distance_ < .95F ? .18F : camera_distance_ < 2 ? 1.5F : .8F;
      camera.position[0] = focus.position[0] - camera_distance_ * std::sin(yaw_);
      camera.position[1] = focus.position[1] + height - camera_distance_ * std::tan(pitch_);
      camera.position[2] = focus.position[2] - camera_distance_ * std::cos(yaw_);
    }
    camera.rotation[0] = look.x;
    camera.rotation[1] = look.y;
    camera.rotation[2] = look.z;
    camera.rotation[3] = look.w;
    checked(c, c.set_camera_pose(id(4), camera), session);
    weapon_range_.update(c, seconds, camera, rotate(look, {0, 0, -1}),
                         player.region, !attachment.attached);
    weapon_range_.present(c, camera, look, !attachment.attached);
    checked(c, c.set_component(id(2), condition), session);
    (void)c.set_component(id(5), session);
  }
  void on_frame(Context &, Frame &f) override {
    f.clear_color = {.3F, .57F, .72F, 1};
  }
};
} // namespace
VICE_GAME_MODULE(Crashout)
