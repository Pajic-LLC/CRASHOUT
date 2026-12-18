#pragma once

class ArcadeCrowd {
public:
  void initialize(Context &context, bool transit = false) {
    transit_ = transit;
    for (unsigned i=0;i<agent_count;++i) {
      CharacterSnapshot actor;
      agents_[i].active = context.read_character(id(8540+i*2),actor)==Result::success;
      agents_[i].delay = i==directory_clerk ? 7.25F : 1.15F+i*.67F;
      agents_[i].seed = 17U+i*113U;
    }
  }

  void update(Context &context, const EntitySnapshot &player, float dt) {
    for (unsigned i=0;i<agent_count;++i) {
      auto &agent = agents_[i];
      if (!agent.active) continue;
      const auto actor_id = id(8540+i*2);
      EntitySnapshot actor;
      CharacterSnapshot motion;
      if (context.read_entity(actor_id,actor)!=Result::success ||
          context.read_character(actor_id,motion)!=Result::success) continue;
      const auto goal = route(i)[agent.goal];
      float dx = static_cast<float>(goal.x-actor.position[0]);
      float dz = static_cast<float>(goal.z-actor.position[2]);
      const float distance = std::hypot(dx,dz);
      Vector3 demand{};
      if (agent.delay > 0.F) {
        agent.delay -= dt;
        if (agent.delay <= 0.F) {
          const auto previous = agent.goal;
          agent.seed = 1664525U*agent.seed+1013904223U;
          agent.goal = i == directory_clerk
            ? (previous+1+((agent.seed>>16U)%2U))%3U
            : (previous+1+((agent.seed>>16U)%3U))%4U;
        }
      } else if (distance < .33F || agent.blocked > 1.8F) {
        agent.blocked = 0;
        agent.delay = goal.pause+static_cast<float>((agent.seed>>16U)%19U)*.11F;
      } else {
        auto provide_clearance = [&](const EntitySnapshot &other, float range) {
          const float away_x = static_cast<float>(actor.position[0]-other.position[0]);
          const float away_z = static_cast<float>(actor.position[2]-other.position[2]);
          const float gap = std::hypot(away_x,away_z);
          if (gap>.04F && gap<range) {
            const float scale = (range-gap)/gap;
            dx += away_x*scale*1.6F;
            dz += away_z*scale*1.6F;
          }
        };
        provide_clearance(player,1.35F);
        for (unsigned other=0;other<agent_count;++other) {
          EntitySnapshot pedestrian;
          if (other!=i && context.read_entity(id(8540+other*2),pedestrian)==Result::success)
            provide_clearance(pedestrian,1.03F);
        }
        const float length = std::max(.01F,std::hypot(dx,dz));
        const float speed = (.89F+i*.09F)*std::clamp(distance/.72F,.30F,1.F);
        demand = {speed*dx/length,0,speed*dz/length};
        agent.blocked = std::hypot(motion.velocity.x,motion.velocity.z)<.12F
          ? agent.blocked+dt : 0.F;
      }
      const float gain = -std::expm1(-dt/.28F);
      context.control_character(actor_id,{motion.velocity.x+(demand.x-motion.velocity.x)*gain,
                                 0,motion.velocity.z+(demand.z-motion.velocity.z)*gain});
      const float actual = std::hypot(motion.velocity.x,motion.velocity.z);
      context.control_animation_mix(actor_id,0,1,std::min(1.F,actual/.6F),
                                     std::clamp(actual*1.15F,.5F,1.15F));
      if (actual>.12F || (agent.delay>0 && distance<.43F)) {
        const auto &q = actor.rotation;
        const float heading = std::atan2(2*(q[3]*q[1]+q[0]*q[2]),1-2*(q[1]*q[1]+q[2]*q[2]));
        const float desired = actual>.12F ? std::atan2(motion.velocity.x,motion.velocity.z) : goal.facing;
        const float angle = heading+std::remainder(desired-heading,6.28318531F)*gain;
        context.set_character_facing(actor_id,{0,std::sin(angle*.5F),0,std::cos(angle*.5F)});
      }
    }
  }

private:
  struct Agent {
    bool active = false;
    unsigned seed = 0, goal = 0;
    float delay = 0, blocked = 0;
  };
  struct Destination { float x,z,pause,facing; };
  const Destination* route(unsigned actor) const {
    if (transit_ && actor == 4) return west_transit_;
    if (transit_ && actor == 6) return east_transit_;
    return destinations_[actor];
  }
  bool transit_ = false;
  static constexpr unsigned agent_count = 8, directory_clerk = 3;
  Agent agents_[agent_count];
  // Shoppers stop to read the directory or browse, while the two staff actors
  // choose service positions within their own counter space.
  static constexpr Destination destinations_[agent_count][4]{
    {{-4.8F,-2.8F,1.3F,-1.57F},{-4.83F,-4.90F,5.6F,-1.57F},
     {-6.80F,-2.45F,1.6F,-1.57F},{-4.5F,-.9F,1.2F,.8F}},
    {{3.7F,-5.7F,1.1F,.2F},{4.7F,-3.2F,3.2F,1.57F},
     {3.9F,-1.3F,2.1F,1.57F},{3.2F,-3.6F,1.1F,.8F}},
    {{9.65F,-.4F,7.8F,-1.57F},{9.75F,-2.4F,2.1F,0},
     {10.4F,-1.65F,3.7F,-1.57F},{10.6F,-.55F,2.5F,-1.57F}},
    {{-6.55F,-3.75F,9.2F,1.57F},{-6.56F,-4.30F,7.1F,1.57F},
     {-6.52F,-4.86F,4.8F,1.57F},{}},
    {{-.82F,4.75F,1.6F,3.14F},{.4F,2.2F,1.2F,3.14F},
     {1.85F,-.58F,3.4F,1.57F},{-2.20F,1.30F,2.6F,-1.57F}},
    {{28.45F,-2.24F,6.8F,.15F},{28.86F,-1.10F,3.4F,-.78F},
     {29.53F,-2.45F,5.0F,.31F},{28.18F,-.02F,3.3F,-1.57F}},
    {{26.04F,6.1F,1.4F,-.75F},{29.71F,5.03F,1.4F,3.14F},
     {31.77F,3.92F,4.5F,3.14F},{26.45F,3.61F,2.7F,-.9F}},
    {{38.20F,-1.66F,7.7F,.26F},{37.18F,-.62F,3.8F,-1.57F},
     {38.43F,-2.78F,4.3F,3.14F},{39.29F,-1.0F,2.9F,1.57F}},
  };
  static constexpr Destination west_transit_[4]{
    {47.6F,7.4F,1.1F,1.57F},{45.2F,7.2F,3.1F,3.14F},
    {50.2F,8.3F,1.5F,1.57F},{52.95F,7.9F,1.2F,1.57F},
  };
  static constexpr Destination east_transit_[4]{
    {68.7F,7.1F,1.8F,1.57F},{69.92F,6.4F,3.5F,0},
    {72.9F,6.1F,4.1F,-1.57F},{68.1F,6.6F,1.6F,-1.57F},
  };
};
