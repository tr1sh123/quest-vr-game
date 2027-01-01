# Web-shooting controls — first native pass

## Controls
- Right Touch controller trigger: hold the right web.
- Left Touch controller trigger: hold the left web.
- Releasing either trigger retracts/hides that hand's test web ray.
- On simple-controller fallback profiles, select/click is used as the trigger equivalent.

## Current implementation
The native OpenXR sample now creates independent left/right boolean actions and binds them to each controller's trigger. While a trigger is held and the corresponding aim pose is valid, a thin five-metre beam is rendered from that controller's aim pose. Both hands can fire independently or together.

This is an input-and-visualization milestone only. The beam is a forward test ray, not yet a physically attached web: there is no world-anchor hit test, rope constraint, gravity/tension solver, swing momentum, web retraction animation, or haptic feedback yet. Do not describe this build as playable web-swinging.

## Next traversal work
1. Add collision queries against explicitly marked anchor geometry.
2. On trigger press, capture a valid anchor point and create a tether.
3. While held, solve rope length/tension and apply forces to a tracked player-body proxy (never directly move the headset camera).
4. On release, preserve velocity and apply comfort-aware limits.
5. Add line rendering from hand to anchor, haptics, and invalid-anchor feedback.
