#pragma once

#include <algorithm>
#include <cmath>

namespace quest::swing {

struct Vec3 {
    float x{0.0f}, y{0.0f}, z{0.0f};

    Vec3 operator+(const Vec3& b) const { return {x + b.x, y + b.y, z + b.z}; }
    Vec3 operator-(const Vec3& b) const { return {x - b.x, y - b.y, z - b.z}; }
    Vec3 operator*(float s) const { return {x * s, y * s, z * s}; }
    Vec3 operator/(float s) const { return s != 0.0f ? *this * (1.0f / s) : Vec3{}; }
    Vec3& operator+=(const Vec3& b) { x += b.x; y += b.y; z += b.z; return *this; }
};

inline float Dot(const Vec3& a, const Vec3& b) { return a.x*b.x + a.y*b.y + a.z*b.z; }
inline float LengthSquared(const Vec3& v) { return Dot(v, v); }
inline float Length(const Vec3& v) { return std::sqrt(LengthSquared(v)); }
inline Vec3 Normalize(const Vec3& v) { const float n = Length(v); return n > 1e-6f ? v / n : Vec3{}; }

struct SwingConfig {
    Vec3 gravity{0.0f, -9.81f, 0.0f};
    float air_drag{0.08f};             // Linear velocity damping per second.
    float max_speed{28.0f};            // Metres per second; safety limit, tune in playtests.
    float max_rope_length{45.0f};
    float min_rope_length{2.0f};
    float reel_speed{7.0f};            // Metres per second while reeling.
    float steering_acceleration{5.0f}; // Tangential player influence, not direct velocity.
    unsigned substeps{4};
};

struct SwingState {
    Vec3 position{}; // Player body reference point, in world metres.
    Vec3 velocity{}; // World metres per second.
    Vec3 anchor{};
    float rope_length{0.0f};
    bool attached{false};
};

class SwingPhysics {
public:
    explicit SwingPhysics(SwingConfig config = {});

    // Attach to a validated world-space anchor. Initial rope length matches current distance.
    bool Attach(SwingState& state, const Vec3& anchor) const;
    // Detach without changing velocity: momentum carries naturally into free flight.
    void Release(SwingState& state) const;
    // Positive input reels in; negative input pays rope out.
    void Reel(SwingState& state, float input, float dt) const;
    // Apply a world-space steering direction; radial force is removed while tethered.
    void Steer(SwingState& state, const Vec3& direction, float input, float dt) const;
    // Call with a fixed or frame delta. Internally subdivides large deltas for stability.
    void Step(SwingState& state, float dt) const;

private:
    SwingConfig config_;
    void StepSubstep(SwingState& state, float dt) const;
    void EnforceTether(SwingState& state) const;
};

} // namespace quest::swing
