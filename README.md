# Quest VR Game — native project workspace

This repository is the development workspace for a standalone Meta Quest 2 VR superhero game.

## Direction
- Target: Meta Quest 2 standalone Android APK.
- Runtime: native Android + OpenXR (not Godot).
- View: first-person VR.
- Core pillars: physically convincing web traversal, wall movement, aerial control, responsive combat, and a cinematic city adventure.
- Quality target: comfort, stable frame pacing, readable interactions, and reliable collision before adding large amounts of content.

## Current build status
The GitHub Actions workflow now builds a **Web of Shadows - Tracking Prototype** APK from Meta's native OpenXR input sample. The sample provides a working OpenXR session, headset pose tracking, left/right controller grip and aim pose actions, and controller rendering/input visualization.

This is a branded integration prototype based on Meta sample code, **not yet our finished custom renderer or game**. It does not yet include our city, character, web anchors, swinging gameplay, or combat. The next engineering step is to replace the sample UI/rendering with our own minimal test scene while retaining the verified OpenXR lifecycle and input layer.

The earlier `quest2-openxr-reference-apk` was only a compositor smoke test. Use the newer `web-of-shadows-quest2-tracking-prototype` artifact for the tracking milestone once its build succeeds.

## Build
1. Open the **Actions** tab.
2. Select **Quest 2 native OpenXR tracking prototype**.
3. Choose **Run workflow** or wait for a push to `main`.
4. Download the `web-of-shadows-quest2-tracking-prototype` artifact from a successful run.

A successful CI build proves Android compilation only. It does not prove installation, launch, controller tracking, or performance on a physical Quest 2. Those must be tested on the headset.

## Native modules
- `native/swing`: engine-independent C++ tether/swing physics module with host-side math tests.
- `native/TRACKING_PROTOTYPE.md`: current OpenXR integration milestone and next steps.

## Project documents
- [Game design](GAME_DESIGN.md)
- [Swing physics](SWING_PHYSICS.md)
- [Licensing and third-party notices](LICENSES.md)

## Target hardware
Meta Quest 2, standalone Android arm64. Builds must be tested on the headset; desktop compilation alone is not a device test.
