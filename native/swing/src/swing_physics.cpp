#include "swing_physics.hpp"

namespace quest::swing {

SwingPhysics::SwingPhysics(SwingConfig config) : config_(config) {
    config_.substeps = std::max(1u, config_.substeps);
    config_.air_drag = std::max(0.0f, config_.air_drag);
    config_.max_speed = std::max(1.0f, config_.max_speed);
    config_.min_rope_length = std::max(0.25f, config_.min_rope_length);
    config_.max_rope_length = std::max(config_.min_rope_length, config_.max_rope_length);
}

bool SwingPhysics::Attach(SwingState& state, const Vec3& anchor) const {
    const float distance = Length(state.position - anchor);
    if (distance < 0.05f) return false;
    state.anchor = anchor;
    state.rope_length = std::clamp(distance, config_.min_rope_length, config_.max_rope_length);
    state.attached = true;
    EnforceTether(state);
    return true;
}

void SwingPhysics::Release(SwingState& state) const {
    state.attached = false;
    state.rope_length = 0.0f;
}

void SwingPhysics::Reel(SwingState& state, float input, float dt) const {
    if (!state.attached || dt <= 0.0f) return;
    const float amount = std::clamp(input, -1.0f, 1.0f) * config_.reel_speed * dt;
    state.rope_length = std::clamp(state.rope_length - amount,
                                   config_.min_rope_length, config_.max_rope_length);
    EnforceTether(state);
}

void SwingPhysics::Steer(SwingState& state, const Vec3& direction, float input, float dt) const {
    if (dt <= 0.0f || !std::isfinite(input)) return;
    Vec3 acceleration = Normalize(direction) * (std::clamp(input, -1.0f, 1.0f) *
                                                   config_.steering_acceleration);
    if (state.attached) {
        const Vec3 radial = Normalize(state.position - state.anchor);
        acceleration = acceleration - radial * Dot(acceleration, radial);
    }
    state.velocity += acceleration * dt;
}

void SwingPhysics::Step(SwingState& state, float dt) const {
    if (dt <= 0.0f || !std::isfinite(dt)) return;
    // Avoid a single huge integration step after a hitch or app pause.
    const float safe_dt = std::min(dt, 0.10f);
    const float h = safe_dt / static_cast<float>(config_.substeps);
    for (unsigned i = 0; i < config_.substeps; ++i) StepSubstep(state, h);
}

void SwingPhysics::StepSubstep(SwingState& state, float dt) const {
    state.velocity += config_.gravity * dt;
    const float damping = std::max(0.0f, 1.0f - config_.air_drag * dt);
    state.velocity = state.velocity * damping;
    state.position += state.velocity * dt;

    if (state.attached) EnforceTether(state);

    const float speed = Length(state.velocity);
    if (speed > config_.max_speed) state.velocity = state.velocity * (config_.max_speed / speed);
}

void SwingPhysics::EnforceTether(SwingState& state) const {
    if (!state.attached) return;
    Vec3 offset = state.position - state.anchor;
    const float distance = Length(offset);
    if (distance <= state.rope_length || distance < 1e-6f) return;

    const Vec3 radial = offset / distance;
    state.position = state.anchor + radial * state.rope_length;

    // A taut rope can pull, but never push: remove only outward radial velocity.
    const float outward_speed = Dot(state.velocity, radial);
    if (outward_speed > 0.0f) state.velocity = state.velocity - radial * outward_speed;
}

} // namespace quest::swing
