# Native OpenXR tracking prototype

## Goal
Produce a standalone Quest 2 APK that enters an OpenXR immersive session and verifies head and both Touch controller tracking before custom gameplay is layered in.

## Current implementation strategy
The CI build uses Meta's XrInput sample from the Meta OpenXR SDK as the initial native Android/OpenXR integration base. That sample demonstrates the OpenXR action system, grip and aim pose actions for both hands, action spaces, and controller rendering. The workflow changes the Android package ID and app label to identify this repository's prototype while retaining upstream license notices.

This is intentionally a foundation step, not a claim that the sample's UI or renderer is our original game code. Keep the upstream license and notices intact when modifying or redistributing its code.

## Acceptance checks
1. Gradle produces an arm64 debug APK.
2. APK launches as an immersive OpenXR app on Quest 2.
3. Head pose updates continuously.
4. Left and right controller grip/aim poses update and controller models follow them.
5. App survives pause/resume and clean session exit without a crash.

CI can check item 1. Items 2–5 require a physical headset and must not be marked complete until tested.

## Next implementation step
Replace the sample's input demonstration with our own minimal low-poly test room and tracking visualization, keeping OpenXR session management and action bindings. Then connect the tracked hand/controller poses to the native player body and the existing native/swing physics module. Do not attach physics directly to the headset camera; the camera remains driven by the tracked head pose.
