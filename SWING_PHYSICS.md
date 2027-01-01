# Web-swing physics prototype

This is the first native C++ traversal module for the Quest 2 project. It is engine-independent and does not depend on Godot or a desktop-only runtime.

## Implemented
- World-space anchor attachment with an initial rope length based on player-to-anchor distance.
- Gravity and light air damping.
- A unilateral rope constraint: the player cannot move beyond the rope length, and only outward radial velocity is removed. Tangential velocity is retained.
- Rope reeling and paying out within configured limits.
- Tangential steering acceleration.
- Release preserves the current velocity so the player continues along the swing arc.
- Substepped integration and a speed safety cap.

## Coordinate and integration contract
- All positions and lengths are metres in a right-handed world coordinate system chosen by the renderer.
- `SwingState.position` is the body reference point, not the headset camera. Keep the tracked head pose separate; never teleport the camera to satisfy the rope.
- Validate a web anchor with a world-space raycast before calling `Attach`. This module deliberately does not decide which surfaces are web-able.
- Call `Step` once per frame using elapsed seconds. For best repeatability, the host should run it from a fixed-step accumulator; the module internally subdivides each accepted delta.
- Resolve world collision after integration (or between substeps in a future collision callback). The current module is not a complete character controller and does not prevent wall penetration.
- On release, do not reset velocity. Apply the resulting body motion through the host's character/collision controller.

## Initial tuning
Defaults are conservative starting values, not final gameplay tuning. Tune rope length, steering, damping, and speed on Quest 2 with comfort options enabled. Do not add artificial camera roll. A comfort vignette and swing-assist setting should be implemented in the VR presentation/input layer, not hidden inside this physics module.

## Build and test locally
```sh
cmake -S native/swing -B build/swing
cmake --build build/swing
ctest --test-dir build/swing --output-on-failure
```

These tests validate math behavior only. They do not prove headset integration, collision quality, or VR comfort.
