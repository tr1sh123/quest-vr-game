# Web of Shadows — Full Game Architecture

## Product target
A standalone, first-person VR superhero action-adventure for Meta Quest 2, built with native Android C++ and OpenXR. Godot is not part of the project.

## Development rule
Build complete connected systems in coherent milestones. Do not call a milestone playable until the APK builds, the feature is exercised on Quest hardware, and its blocking bugs are addressed. CI compilation alone does not prove headset behavior.

## Runtime architecture
- **OpenXR platform layer:** instance/session lifecycle, swapchains, frame timing, reference spaces, controller action sets, haptics, and Android lifecycle.
- **Player rig:** tracked head and hands; a separate collision capsule/body root; comfort-aware locomotion that never drives the headset pose directly.
- **Traversal:** hand-origin web casts, anchor validation, tether constraints, rope length/reel input, gravity, momentum, release impulse, wall contact, climbing, and recovery.
- **World:** streamed city districts, modular buildings, rooftop/street collision, interaction volumes, mission triggers, and navigation landmarks.
- **Rendering:** Quest 2 mobile forward rendering, baked lighting where possible, limited dynamic lights, LODs, occlusion, foveation where supported, and GPU/CPU profiling.
- **Character and suit:** original character rig, first-person forearms/hands, suit materials, animation states, damage and cosmetic variants.
- **Combat:** enemy state machines, telegraphed attacks, dodge windows, web restraint, hit reactions, and boss encounter logic.
- **Campaign:** mission state, objectives, dialogue, checkpoints, save data, cinematic sequences, and progression.
- **Audio and feedback:** spatial sound, web launch/attach/release cues, controller haptics, and accessibility/comfort options.

## Milestone gates
1. **Native foundation:** stable launch/resume/exit, tracked hands, controller actions, debug telemetry.
2. **Traversal vertical slice:** accurate aim rays, surface hit tests, two independent web anchors, rope constraints, momentum and release, wall contact, comfort settings.
3. **Playable encounter:** one arena, one enemy type, combat loop, checkpoint/restart.
4. **City vertical slice:** one dense but optimized district, rooftops and streets, traversal route, one mission start-to-finish.
5. **Campaign and presentation:** original suit/character assets, story scenes, dialogue, mission progression, audio and UI.
6. **Content expansion and release QA:** additional districts, enemies, suits, accessibility, performance, crash and save testing, licensing review.

## Performance and comfort requirements
- Target stable 72 Hz on Quest 2; profile on-device rather than assuming desktop performance.
- Keep the head pose independent from artificial locomotion.
- Offer snap/smooth turning, vignette, swing assistance, motion intensity and recenter controls.
- Avoid forced camera roll and sudden scripted acceleration.
- Use LODs, baked/static lighting and conservative transparent effects.

## Current verified status
The existing APK is an OpenXR training-room prototype based on Meta's XrInput sample. It has been installed and launched by the developer on Quest 2, showing the prototype room and head tracking. It is not yet a full game. CI must pass after each native code change; controller web actions and web visuals remain unverified until a successful build and headset test.
