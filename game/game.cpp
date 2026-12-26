#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <source_location>
#include <cstring>
#include <initializer_list>
#include <limits>
#include <utility>
#include <vice/runtime/module_api.hpp>
#if __has_include("motor_layers.hpp")
#include <vice/runtime/motor_audio.hpp>
extern "C" VICE_GAME_MODULE_EXPORT void vice_enable_motor_audio_v1() {}
#endif
#include "gameplay_controls.hpp"
namespace {
using namespace vice::runtime::module;
#include "foot_bindings.hpp"
#include "secondary_bindings.hpp"
#include "follow_camera.hpp"
#include "locomotion.hpp"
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
#if __has_include("m3_preview.hpp") || __has_include("motor_layers.hpp")
constexpr Vector3 driver_seat{.30F, -.686F, -.20F};
#else
constexpr Vector3 driver_seat{-.35F, -.64F, -.15F};
#endif
constexpr RelationKey knows() { return {id(1), id(4100), id(3)}; }
constexpr RelationKey owns() { return {id(3), id(4101), id(2)}; }
Quaternion multiply(Quaternion a,Quaternion b) {return {a.w*b.x+a.x*b.w+a.y*b.z-a.z*b.y,a.w*b.y-a.x*b.z+a.y*b.w+a.z*b.x,a.w*b.z+a.x*b.y-a.y*b.x+a.z*b.w,a.w*b.w-a.x*b.x-a.y*b.y-a.z*b.z};}
Vector3 rotate(Quaternion q,Vector3 v) {auto p=multiply(multiply(q,{v.x,v.y,v.z,0}),{-q.x,-q.y,-q.z,q.w});return {p.x,p.y,p.z};}
#if __has_include("motor_layers.hpp")
#include "motor_layers.hpp"
// Audio calibration for the supercharged V8 preview. Physics owns body motion.
constexpr MotorTune motor_tune{
    .idle=675, .limit=6700, .radius=.375F, .final_drive=2.62F, .reverse=3.30F,
    .stall=2450, .shift_seconds=.145F, .induction_start=2360, .induction_full=3920,
    .ratios={4.71F,3.14F,2.11F,1.67F,1.29F,1.F,.84F,.67F}, .gears=8};
#endif
#include "arcade_audio.hpp"
#include "arcade_crowd.hpp"
#if __has_include("brickell_lighting_bindings.hpp")
#include "brickell_lighting_bindings.hpp"

void set_brickell_look(Context &context, bool night) {
  using namespace brickell_lighting;
  if (context.set_camera_environment(id(4), night ? brickell_lighting::night : day) != Result::success)
    return;
  auto apply = [&](const Light &light, float intensity, bool enabled) {
    LightControl control;
    std::copy_n(light.rotation, 4, control.rotation);
    control.color = light.color;
    control.intensity = intensity;
    control.enabled = enabled;
    return context.control_light(light.entity, control) == Result::success;
  };
  bool applied = apply(sun, night ? 0.0F : sun.intensity, !night);
  for (const auto &lamp : lamps)
    applied = apply(lamp, lamp.intensity * (night ? 1.0F : .18F), true) && applied;
  for (const auto &window : windows)
    applied = (context.set_render_material(window.entity,night ? window.after_dark : window.daytime)
               == Result::success) && applied;
  context.log(applied ? LogLevel::info : LogLevel::error,
              applied ? (night ? "Brickell night lighting" : "Brickell daylight")
                      : "Incomplete Brickell lighting update");
}
#endif
#if __has_include("centre_wardrobe.hpp")
#include "centre_wardrobe.hpp"
#endif
class Crashout final : public Game {
#if __has_include("centre_wardrobe.hpp")
  bool espresso_ = false, indigo_ = false, gold_ = false;
  void toggle_finish(Context &c, bool &active, unsigned part, unsigned normal, unsigned alternate) {
    if (c.set_render_material(id(part), id(active ? normal : alternate)) == Result::success) {
      active = !active;
      c.log(LogLevel::info, "Tyler material changed");
    } else {
      c.log(LogLevel::error, "Tyler material change rejected");
    }
  }
#endif
  bool forward_ = false, back_ = false, left_ = false, right_ = false,
       brake_ = false, orbit_ = false;
  FollowCamera camera_;
  Locomotion gait_;
  ArcadeAudio sound_;
#if __has_include("motor_layers.hpp")
  MotorDrive motor_;
  VehicleLampDriver lamp_driver_;
  bool lamp_toggle_=false;
#endif
  ArcadeCrowd crowd_;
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
    camera_.restore(c, id(4), initial_camera, carrier.attached ? initial_car : initial_player);
    sound_.initialize(c,id(1));
#if __has_include("motor_layers.hpp")
    motor_ = {};
    lamp_driver_.forget();
    lamp_toggle_=false;
    if (c.bind_motor(id(2),motor_layers,std::size(motor_layers),motor_tune.idle) != Result::success) {
      c.log(LogLevel::error,"Vehicle sound bank failed to bind. Check VICE motor audio support.");
      return false;
    }
    c.log(LogLevel::info,"Supercharged V8 motor bank active");
#endif
#if __has_include("brickell_lighting_bindings.hpp")
    crowd_.initialize(c, brickell_lighting::transit);
#else
    crowd_.initialize(c);
#endif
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
    if (e.kind == EventKind::mouse_move && orbit_)
      camera_.orbit(static_cast<float>(e.delta_x)*.003F, static_cast<float>(e.delta_y)*.002F);
    if (e.kind != EventKind::key)
      return;
    const auto k = static_cast<Key>(e.code);
    bool down = (e.flags & 1U) != 0;
    if(down && !(e.flags & 2U)) {
#if __has_include("brickell_lighting_bindings.hpp")
      if (k == Key::digit_1 || k == Key::digit_2) set_brickell_look(c, k == Key::digit_2);
#endif
#if __has_include("centre_wardrobe.hpp")
      if (k == Key::h && has_hair) toggle_finish(c, espresso_, 8655, 8682, 8770);
      if (k == Key::j && has_studs) toggle_finish(c, gold_, 8657, 8683, 8772);
      if (k == Key::k) toggle_finish(c, indigo_, 8653, 8761, 8771);
#endif
#if __has_include("motor_layers.hpp")
      if(k==Key::l) lamp_toggle_=!lamp_toggle_;
#endif
      if(k==Key::q) camera_.orbit(-.26179939F,0);
      if(k==Key::r) camera_.orbit(.26179939F,0);
      if(k==Key::c) camera_.zoom();
      if(k==Key::g) gait_.toggle_jog();
      if(k==Key::t) sound_.next_station(c);
      if(k==Key::b) camera_.shoulder();
      if(k==Key::z) camera_.change_fov(-.06981317F);
      if(k==Key::x) camera_.change_fov(.06981317F);
      if(k==Key::v || k==Key::n) {
        EntitySnapshot actor;
        if(c.read_entity(id(1),actor)==Result::success) camera_.inspect(actor,k==Key::n);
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
        if (talk(c, session, condition)) sound_.reply(c,id(3));
        (void)c.set_component(id(5), session);
      }
    }
  }
  void on_update(Context &c, double seconds) override {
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
      const float demand = std::hypot(desired.x,desired.z);
      const float dot = v.x*desired.x+v.z*desired.z;
      const float acceleration = (demand < .05F || dot < 0.F) ? 5.2F : 3.15F;
      const float f=d>0 ? std::min(1.F,acceleration*dt/d):0;
      return c.control_character(id(1),{v.x+dx*f,0,v.z+dz*f});
    };
    if (field(session, 3).boolean) {
      auto &phase = field(session, 2).integer;
      if (phase == 0) {
        if (player.position[0] < -2.1) {
          checked(c, walk({1.6F, 0, 0}), session);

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

      const float yaw = camera_.heading();
      const float walk_speed = gait_.speed(brake_) / std::max(1.F, std::hypot(f, s));
      checked(
          c,
          walk({walk_speed * (f * std::sin(yaw) - s * std::cos(yaw)), 0,
                walk_speed * (f * std::cos(yaw) + s * std::sin(yaw))}),
          session);
    }
    const float actual_speed=std::hypot(locomotion.velocity.x,locomotion.velocity.z);
    const float gait_speed=std::hypot(locomotion.velocity.x-locomotion.ground_velocity.x,
                                      locomotion.velocity.z-locomotion.ground_velocity.z);
    checked(c, gait_.animate(c,id(1),gait_speed,dt,attachment.attached != 0), session);
#if __has_include("m3_preview.hpp") || __has_include("motor_layers.hpp")
    if (attachment.attached) {
      // Carrier offsets follow the chassis, but the character retains its walking yaw.
      const auto &q = car.rotation;
      checked(c, c.set_character_facing(id(1), {q[0], q[1], q[2], q[3]}), session);
    }
#endif
    if(!attachment.attached) {
      if(actual_speed>.08F) {
        const auto &q=player.rotation;
        const float current=std::atan2(2*(q[3]*q[1]+q[0]*q[2]),1-2*(q[1]*q[1]+q[2]*q[2]));
        const float target=std::atan2(locomotion.velocity.x,locomotion.velocity.z);
        const float error = std::remainder(target-current,6.283185308F);
        const float turn_gain = -std::expm1(-7.5F*dt);
        const float angle = current + std::clamp(error*turn_gain,-5.5F*dt,5.5F*dt);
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
    checked(c, camera_.update(c, id(4), attachment.attached ? id(2) : id(1),
                              attachment.attached ? car : player, attachment.attached != 0, dt),
            session);
#if __has_include("motor_layers.hpp")
    // Driver demand precedes the handling controller's speed-dependent force cap.
    // The handbrake already suppresses drive torque in that controller.
    bool rev = false;
    std::optional<bool> reverse;
    bool service=false;
    if (auto *input = crashout_gamepad::Controller::active; input && attachment.attached) {
      service=input->service_brake;
      reverse=input->reverse_selected;
      const float gas = std::max(float(forward_),crashout_gamepad::trigger(input->pad.rt));
      const float back = std::max(float(back_),crashout_gamepad::trigger(input->pad.lt));
      const bool hand = brake_ || input->pad.rb;
      rev = hand && std::abs(vehicle.forward_speed) < .5F;
      vehicle.throttle = (hand && !rev) || (gas > .025F && back > .025F) ? 0.F : gas-back;
    }
    checked(c,lamp_driver_.apply(c,id(2),lamp_toggle_,reverse,service),session);
    lamp_toggle_=false;
    if (motor_.update(motor_tune,vehicle,dt,rev)) {
      const float gain = attachment.attached ? .86F : .58F;
      checked(c,c.control_motor(id(2),motor_.rpm,motor_.load,motor_.boost,gain),session);
    }
#endif
    sound_.update(c,id(1),car,locomotion,attachment.attached != 0,dt);
    crowd_.update(c,player,dt);
    checked(c, c.set_component(id(2), condition), session);
    (void)c.set_component(id(5), session);
  }
  void on_frame(Context &, Frame &f) override {
    f.clear_color = {.3F, .57F, .72F, 1};
  }
};
} // namespace
extern "C" VICE_GAME_MODULE_EXPORT bool vice_game_module_load(std::uint32_t version,
  const vice::runtime::module::HostApi* host,vice::runtime::module::ModuleApi* out) noexcept {
  return vice::runtime::module::detail::load<Crashout>(version,host,out) && crashout_gamepad::wrap(out);
}
