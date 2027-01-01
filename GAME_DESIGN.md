# Game Design — working brief

## Identity
**Working title:** Spider-Man: Web of Shadows  
**Platform:** Meta Quest 2 standalone VR  
**Perspective:** First-person VR  
**Development route:** Native Android + OpenXR. Godot is explicitly out of scope.

The title is a working title only. A similarly named existing Spider-Man game exists, so the title and all Marvel/Spider-Man branding must be cleared for the intended distribution before public release.

## Creative direction
A Black teenage superhero protects a dense modern city. The game should feel agile, expressive, and physical rather than like a flat-screen game with a headset camera.

## Core experience
1. **Web traversal:** aim at valid anchor surfaces, attach a web, build and release tension, conserve momentum, and chain swings.
2. **Wall movement:** climb and run along suitable surfaces with clear transitions and comfort-aware camera behavior.
3. **Aerial control:** steer body orientation and momentum without sudden artificial camera snaps.
4. **Combat:** readable enemy telegraphs, responsive dodges, web-based control, and impact feedback.
5. **City exploration:** a compact, performant vertical slice first; expand only after traversal and comfort are reliable.
6. **Story:** cinematic origin and character-driven missions, introduced after the movement foundation works.

## VR design requirements
- Stable frame pacing is more important than expensive visual effects.
- Avoid forced camera movement, abrupt acceleration, and unexpected camera roll.
- Provide comfort options: snap/smooth turning, vignette strength, swing assist, and motion intensity.
- Keep hand/controller interactions predictable and use clear feedback for valid web anchors.
- Test locomotion with real headset users before increasing speed or complexity.

## Development milestones
### M0 — build and runtime validation
- Build a minimal native OpenXR APK.
- Confirm it launches on Quest 2 and enters/exits the XR session correctly.
- Record headset model, OS/runtime version, frame rate, and crash logs.

### M1 — interaction sandbox
- Controller pose/input, hand presence, simple geometry, collision, and a safe test room.
- No open city yet.

### M2 — traversal prototype
- Web anchor selection, tether constraint, swing forces, release momentum, wall contact, and recovery.
- Tune comfort and physics before adding content.

### M3 — combat and encounter
- One enemy archetype, readable attacks, web control, hit feedback, and reset flow.

### M4 — city vertical slice
- One polished neighborhood block, rooftops, street-level traversal, mission start/end, and performance profiling.

### M5 — story and content production
- Expand missions, characters, suits, audio, environments, and progression only after the vertical slice is stable.

## Definition of a testable build
A build is not called testable until it launches on Quest 2, has a repeatable play loop, no blocking crashes, functional controller input, reliable collision, and documented comfort/performance checks.
