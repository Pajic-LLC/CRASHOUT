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
#include "radio_catalog.generated.hpp"
#include "radio_pad.hpp"
#include "radio_hud.hpp"
#include "radio_wheel.hpp"
#include "radio_focus.hpp"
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
constexpr Vector3 driver_seat{-.35F, -.64F, -.15F};
constexpr RelationKey knows() { return {id(1), id(4100), id(3)}; }
constexpr RelationKey owns() { return {id(3), id(4101), id(2)}; }
Quaternion multiply(Quaternion a,Quaternion b) {return {a.w*b.x+a.x*b.w+a.y*b.z-a.z*b.y,a.w*b.y-a.x*b.z+a.y*b.w+a.z*b.x,a.w*b.z+a.x*b.y-a.y*b.x+a.z*b.w,a.w*b.w-a.x*b.x-a.y*b.y-a.z*b.z};}
Vector3 rotate(Quaternion q,Vector3 v) {auto p=multiply(multiply(q,{v.x,v.y,v.z,0}),{-q.x,-q.y,-q.z,q.w});return {p.x,p.y,p.z};}
#include "arcade_audio.hpp"
#include "radio_controls.hpp"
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
class Crashout final : public Game {
  bool forward_ = false, back_ = false, left_ = false, right_ = false,
       brake_ = false, orbit_ = false;
  FollowCamera camera_;
  Locomotion gait_;
  ArcadeAudio sound_;
  RadioControls radio_;
  // Use a separate schema, so pre-radio eight-field SessionState checkpoints
  // still load. AudioEmitter state holds the station clock, not the tuned slot.
  static constexpr unsigned radio_state_id=4400;
  int persisted_radio_=-2;
  void write_radio_selection(Context &c) {
    if(persisted_radio_==sound_.tuned())return;
    auto radio=data(radio_state_id,{ComponentKind::integer});
    field(radio,1).integer=sound_.tuned();
    if(c.set_component(id(5),radio)==Result::success)persisted_radio_=sound_.tuned();
  }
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
                {{"kind", K::integer}, {"amount", K::real}}) ||
        !schema(c, radio_state_id, "RadioState", {{"tuned_slot", K::integer}}))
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
    sound_.initialize(c,id(1));
    ComponentData radio_state;
    persisted_radio_=-2;
    if(c.read_component(id(5),id(radio_state_id),radio_state)==Result::success
       && radio_state.field_count==1 && radio_state.fields[0].id==1
       && radio_state.fields[0].kind==ComponentKind::integer){
      const auto slot=field(radio_state,1).integer;
      if(slot>=-1 && slot<8){
        sound_.select(-1);
        sound_.select(static_cast<int>(slot));
        persisted_radio_=static_cast<int>(slot);
      }
    }
    sound_.refresh_program(c);
    write_radio_selection(c);
    c.log(LogLevel::info,
          "CRASHOUT First Block: WASD/arrows move or drive, E enter/exit, F "
          "talk, Space brake. Prototype content.");
    return c.set_component(id(5), session) == Result::success;
  }
  void on_event(Context &c, const Event &e) override {
    const int tuned_before=sound_.tuned();
    if(radio_.event(c,e,sound_)){
      if(tuned_before!=sound_.tuned()){
        sound_.refresh_program(c);
        write_radio_selection(c);
        radio_.announce(c,sound_);
      }
      return;
    }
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
      if(k==Key::q) camera_.orbit(-.26179939F,0);
      if(k==Key::r) camera_.orbit(.26179939F,0);
      if(k==Key::c) camera_.zoom();
      if(k==Key::g) gait_.toggle_jog();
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
    checked(c, gait_.animate(c,id(1),actual_speed,dt,attachment.attached != 0), session);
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
    const auto* track_before=sound_.track();
    sound_.update(c,id(1),car,locomotion,attachment.attached != 0,dt);
    if(track_before!=sound_.track())radio_.announce(c,sound_);
    write_radio_selection(c);
    crowd_.update(c,player,dt);
    checked(c, c.set_component(id(2), condition), session);
    (void)c.set_component(id(5), session);
  }
  void on_frame(Context &c, Frame &f) override {
    // Pad input must run at normal frame cadence, not slowed simulation time.
    CharacterAttachmentSnapshot seat{};
    const bool in_car=c.read_character_attachment(id(1),seat)==Result::success&&seat.attached;
    const int previous=sound_.tuned();
    const auto* previous_track=sound_.track();
    radio_.poll(crashout_radio_native::poll(),in_car,sound_);
    sound_.refresh_program(c);
    if(previous!=sound_.tuned()||previous_track!=sound_.track())radio_.announce(c,sound_);
    const auto wheel=radio_.view(sound_);
    crashout_radio::request_focus(f,wheel.visible&&in_car);
    crashout_radio_native::present(wheel);
    f.clear_color = {.3F, .57F, .72F, 1};
  }
  void on_stop(Context &) override { crashout_radio_native::shutdown(); }
};
} // namespace
VICE_GAME_MODULE(Crashout)
