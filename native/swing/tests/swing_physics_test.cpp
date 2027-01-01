#include "swing_physics.hpp"

#include <cassert>
#include <cmath>
#include <iostream>

using namespace quest::swing;

static bool Near(float a, float b, float eps = 0.02f) {
    return std::fabs(a - b) <= eps;
}

int main() {
    SwingPhysics physics;
    {
        SwingState s;
        s.position = {0.0f, 10.0f, 0.0f};
        physics.Step(s, 0.1f);
        assert(s.velocity.y < 0.0f);
        assert(s.position.y < 10.0f);
    }
    {
        SwingState s;
        s.position = {0.0f, 0.0f, 0.0f};
        s.velocity = {0.0f, 0.0f, 8.0f};
        assert(physics.Attach(s, {0.0f, 0.0f, -5.0f}));
        const float rope = s.rope_length;
        s.velocity = {0.0f, 0.0f, 12.0f};
        physics.Step(s, 0.05f);
        assert(Length(s.position - s.anchor) <= rope + 0.001f);
        assert(Near(s.velocity.z, 0.0f, 0.05f)); // outward radial speed removed
    }
    {
        SwingState s;
        s.position = {0.0f, 0.0f, 0.0f};
        s.velocity = {6.0f, 2.0f, 0.0f};
        assert(physics.Attach(s, {0.0f, 0.0f, -8.0f}));
        // Give it tangential momentum and verify release does not zero it.
        s.velocity = {6.0f, 2.0f, 0.0f};
        const Vec3 before = s.velocity;
        physics.Release(s);
        assert(!s.attached);
        assert(Near(s.velocity.x, before.x));
        assert(Near(s.velocity.y, before.y));
        physics.Step(s, 0.01f);
        assert(s.velocity.x > 5.9f);
    }
    {
        SwingState s;
        s.position = {0.0f, 0.0f, 0.0f};
        assert(physics.Attach(s, {0.0f, 0.0f, -10.0f}));
        const float old_length = s.rope_length;
        physics.Reel(s, 1.0f, 0.25f);
        assert(s.rope_length < old_length);
    }

    std::cout << "Swing physics tests passed\n";
    return 0;
}
