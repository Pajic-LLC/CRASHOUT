// Controller behavior needs to remain stable when presentation cadence changes.
#include <cassert>
#include <cmath>
#include "../game/on_foot_follow.hpp"
#include "../game/driving_dynamics.hpp"

int main() {
    constexpr float dt = 1.f / 120;
    crashout_gamepad::FootFollow foot;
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

    crashout_drive::Handling a, b;
    auto long_frame = a.update(.25f, 8, .95f, 0, .8f, false);
    crashout_drive::Command short_frame;
    for (int i = 0; i < 30; ++i)
        short_frame = b.update(dt, 8, .95f, 0, .8f, false);
    assert(std::abs(long_frame.steer - short_frame.steer) < 1.e-4f);
    assert(std::abs(long_frame.throttle - short_frame.throttle) < 1.e-4f);
    assert(std::abs(long_frame.brake - short_frame.brake) < 1.e-4f);
    a.reset();
    auto stopped = a.update(0, 0, 0, 0, 0, false);
    assert(stopped.throttle == 0 && stopped.steer == 0 && stopped.brake == 0);
}
