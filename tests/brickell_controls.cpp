// Controller behavior needs to remain stable when presentation cadence changes.
#include <cassert>
#include <cmath>
#include <vice/runtime/standard_gameplay_controls.hpp>
namespace gameplay=vice::runtime::module::gameplay;

int main() {
    constexpr float dt = 1.f / 120;
    gameplay::FootFollow foot;
    foot.reset();
    foot.input(0, 1, 0, dt);
    for (int i = 1; i <= 240; ++i) {
        foot.input(0, 1, foot.tau * i / 240, dt);
        foot.follow(0, -.1f, 0, 2, 1, dt, false);
        assert(std::abs(foot.basis) < 1.e-6f);
    }
    auto turn = foot.follow(.5f, -.1f, 0, 2, 1, dt, false);
    assert(turn.yaw < 0 && std::abs(turn.yaw) < .05f);
    assert(foot.follow(.5f, -.1f, 0, 2, 1, dt, true).yaw == 0);
    assert(foot.follow(.5f, -.1f, 0, 2, 1, dt, false).yaw == 0);
    foot.keys[0] = true;
    foot.sprint = true;
    foot.unfocus();
    assert(!foot.moving && !foot.sprint && foot.kb_y() == 0);
    foot.input(.01f, 0, 1, dt);
    assert(!foot.moving);
    foot.input(0, 1, 1, dt);
    assert(foot.basis == 1);

    gameplay::Handling a, b;
    auto long_frame = a.update(.25f, 8, .95f, 0, .8f, false);
    gameplay::Command short_frame;
    for (int i = 0; i < 30; ++i)
        short_frame = b.update(dt, 8, .95f, 0, .8f, false);
    assert(std::abs(long_frame.steer - short_frame.steer) < 1.e-4f);
    assert(std::abs(long_frame.throttle - short_frame.throttle) < 1.e-4f);
    assert(std::abs(long_frame.brake - short_frame.brake) < 1.e-4f);
    a.reset();
    auto stopped = a.update(0, 0, 0, 0, 0, false);
    assert(stopped.throttle == 0 && stopped.steer == 0 && stopped.brake == 0);
    gameplay::Handling lamps;
    const auto coast=lamps.update(.2f,5,0,0,0,false);
    assert(coast.brake>0 && !coast.service_brake && !coast.reverse_gear);
    const auto park=lamps.update(.2f,0,0,0,0,true);
    assert(park.brake>.5f && !park.service_brake);
    assert(lamps.update(.2f,5,0,1,0,false).service_brake);
    assert(!lamps.update(.1f,0,0,1,0,false).reverse_gear);
    const auto reversed=lamps.update(.2f,0,0,1,0,false);
    assert(reversed.reverse_gear && !reversed.service_brake);
    const auto released=lamps.update(.2f,-3,0,0,0,false);
    assert(released.reverse_gear && !released.service_brake && released.brake>0);
    const auto opposing=lamps.update(.1f,-3,1,0,0,false);
    assert(opposing.reverse_gear && opposing.service_brake);
    assert(lamps.update(.22f,0,1,0,0,false).reverse_gear==false);
}
