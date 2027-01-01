# Quest VR Game — project workspace

This repository is the development workspace for a standalone Meta Quest 2 VR superhero game.

## Direction
- Target: Meta Quest 2 standalone Android APK.
- Runtime: native Android + OpenXR (not Godot).
- View: first-person VR.
- Core pillars: physically convincing web traversal, wall movement, aerial control, responsive combat, and a cinematic city adventure.
- Quality target: comfort, stable frame pacing, readable interactions, and reliable collision before adding large amounts of content.

## Important current status
This repository is being set up. It does **not** yet contain the finished game or a custom gameplay APK.

The GitHub Actions workflow currently builds Meta's OpenXR compositor reference sample as a **toolchain smoke test**. That APK is not the game and does not contain the planned hero, city, swinging, combat, or story. Its purpose is to confirm that the Android/OpenXR build environment can produce an APK for Quest-class hardware.

## Build check
1. Open the **Actions** tab.
2. Select **Quest 2 OpenXR build check**.
3. Choose **Run workflow** (or wait for a matching push).
4. When it succeeds, open the run and download the `quest2-openxr-reference-apk` artifact.

Do not treat a successful reference build as proof that the actual game is complete or Quest-tested.

## Project documents
- [Game design](GAME_DESIGN.md)
- [Licensing and third-party notices](LICENSES.md)

## Target hardware
Meta Quest 2, standalone Android arm64. Builds must be tested on the headset; desktop compilation alone is not a device test.
