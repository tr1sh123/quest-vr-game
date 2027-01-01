#!/usr/bin/env python3
"""Patch Meta's XrInput sample with the Web of Shadows room and first web-shoot controls."""
from pathlib import Path
import os

p = Path(os.environ["RUNNER_TEMP"]) / "Meta-OpenXR-SDK/Samples/XrSamples/XrInput/Src/main.cpp"
s = p.read_text()

def replace_once(old, new, label):
    global s
    count = s.count(old)
    assert count == 1, f"{label}: expected one anchor, found {count}; refusing unsafe patch."
    s = s.replace(old, new)

def replace_first(old, new, label):
    global s
    count = s.count(old)
    assert count >= 1, f"{label}: expected at least one anchor, found {count}; refusing unsafe patch."
    s = s.replace(old, new, 1)

# Add two independent boolean trigger actions, one per Touch controller.
replace_once(
'''        actionGrabRelease_ = CreateAction(
            actionSetWorld_,
            XR_ACTION_TYPE_BOOLEAN_INPUT,
            "activate_tool",
            "Activate Tool",
            2,
            bothHands);
''',
'''        actionGrabRelease_ = CreateAction(
            actionSetWorld_,
            XR_ACTION_TYPE_BOOLEAN_INPUT,
            "activate_tool",
            "Activate Tool",
            2,
            bothHands);

        actionWebShootLeft_ = CreateAction(
            actionSetWorld_, XR_ACTION_TYPE_BOOLEAN_INPUT,
            "web_shoot_left", "Shoot left web", 1, &leftHandPath_);
        actionWebShootRight_ = CreateAction(
            actionSetWorld_, XR_ACTION_TYPE_BOOLEAN_INPUT,
            "web_shoot_right", "Shoot right web", 1, &rightHandPath_);
''',
"web trigger actions")

# Bind the trigger on each hand for standard Touch and Touch Pro profiles.
replace_first(
'''            {actionGrabRelease_,        "/user/hand/left/input/squeeze/value"},
            {actionRotateCube_,''',
'''            {actionGrabRelease_,        "/user/hand/left/input/squeeze/value"},
            {actionWebShootLeft_,       "/user/hand/left/input/trigger/value"},
            {actionRotateCube_,''',
"left Touch trigger binding")
replace_first(
'''            {actionGrabRelease_,        "/user/hand/right/input/squeeze/value"},
            {actionScaleCube_,''',
'''            {actionGrabRelease_,        "/user/hand/right/input/squeeze/value"},
            {actionWebShootRight_,      "/user/hand/right/input/trigger/value"},
            {actionScaleCube_,''',
"right Touch trigger binding")
# Same binding declarations occur in the Touch Pro list; replace the remaining pair.
replace_first(
'''            {actionGrabRelease_,        "/user/hand/left/input/squeeze/value"},
            {actionRotateCube_,''',
'''            {actionGrabRelease_,        "/user/hand/left/input/squeeze/value"},
            {actionWebShootLeft_,       "/user/hand/left/input/trigger/value"},
            {actionRotateCube_,''',
"left Touch Pro trigger binding")
replace_first(
'''            {actionGrabRelease_,        "/user/hand/right/input/squeeze/value"},
            {actionScaleCube_,''',
'''            {actionGrabRelease_,        "/user/hand/right/input/squeeze/value"},
            {actionWebShootRight_,      "/user/hand/right/input/trigger/value"},
            {actionScaleCube_,''',
"right Touch Pro trigger binding")

# Fallback simple-controller bindings use select/click.
replace_once(
'''            {actionGrabRelease_,        "/user/hand/left/input/select/click"},
            {actionSpawnCube_,''',
'''            {actionGrabRelease_,        "/user/hand/left/input/select/click"},
            {actionWebShootLeft_,       "/user/hand/left/input/select/click"},
            {actionSpawnCube_,''',
"left simple-controller binding")
replace_once(
'''            {actionGrabRelease_,        "/user/hand/right/input/select/click"},
            {actionSpawnCube_,''',
'''            {actionGrabRelease_,        "/user/hand/right/input/select/click"},
            {actionWebShootRight_,      "/user/hand/right/input/select/click"},
            {actionSpawnCube_,''',
"right simple-controller binding")

# Initialize two inexpensive beam renderers. Their length/pose is updated from tracked aim poses.
replace_once(
'''        sceneRenderer_.Init(sceneGeometry_.ToGeometryDescriptor());

        //  --- UI setup''',
'''        sceneRenderer_.Init(sceneGeometry_.ToGeometryDescriptor());

        OVRFW::GeometryBuilder webBeamGeometry;
        webBeamGeometry.Add(
            OVRFW::BuildUnitCubeDescriptor(),
            OVRFW::GeometryBuilder::kInvalidIndex,
            OVR::Vector4f(0.88f, 0.92f, 1.0f, 1.0f));
        webBeamLeftRenderer_.DiffuseColor = OVR::Vector4f(0.88f, 0.92f, 1.0f, 1.0f);
        webBeamRightRenderer_.DiffuseColor = OVR::Vector4f(0.88f, 0.92f, 1.0f, 1.0f);
        webBeamLeftRenderer_.Init(webBeamGeometry.ToGeometryDescriptor());
        webBeamRightRenderer_.Init(webBeamGeometry.ToGeometryDescriptor());
        webBeamLeftRenderer_.SetScale({0.008f, 0.008f, 0.001f});
        webBeamRightRenderer_.SetScale({0.008f, 0.008f, 0.001f});

        //  --- UI setup''',
"web beam renderer initialization")

# Read trigger state after the aim spaces have been located. The current pass is a visible
# controller-to-forward-ray prototype; anchor validation and tether physics are a later milestone.
replace_once(
'''        OXR(xrLocateSpace(spaceCubeAimRight_, mainReferenceSpace_, time, &locationCubeAimRight_));

        // It is also possible to use xrLocateSpace between action spaces''',
'''        OXR(xrLocateSpace(spaceCubeAimRight_, mainReferenceSpace_, time, &locationCubeAimRight_));

        const auto webLeftState = GetActionStateBoolean(actionWebShootLeft_, leftHandPath_);
        const auto webRightState = GetActionStateBoolean(actionWebShootRight_, rightHandPath_);
        webLeftActive_ = webLeftState.isActive && webLeftState.currentState;
        webRightActive_ = webRightState.isActive && webRightState.currentState;

        auto updateWebBeam = [](OVRFW::GeometryRenderer& renderer,
                                const XrSpaceLocation& aimLocation, bool active) {
            if (active &&
                (aimLocation.locationFlags & XR_SPACE_LOCATION_POSITION_VALID_BIT) &&
                (aimLocation.locationFlags & XR_SPACE_LOCATION_ORIENTATION_VALID_BIT)) {
                OVR::Posef aimPose = FromXrPosef(aimLocation.pose);
                constexpr float kRayLength = 5.0f;
                OVR::Posef beamPose = aimPose;
                beamPose.Translation = aimPose.Transform({0.0f, 0.0f, -kRayLength * 0.5f});
                renderer.SetPose(beamPose);
                renderer.SetScale({0.008f, 0.008f, kRayLength});
            } else {
                renderer.SetScale({0.008f, 0.008f, 0.001f});
            }
            renderer.Update();
        };
        updateWebBeam(webBeamLeftRenderer_, locationCubeAimLeft_, webLeftActive_);
        updateWebBeam(webBeamRightRenderer_, locationCubeAimRight_, webRightActive_);

        // It is also possible to use xrLocateSpace between action spaces''',
"web trigger state and ray update")

# Add both beams to the render pass.
replace_once(
'''        sceneRenderer_.Render(out.Surfaces);
''',
'''        sceneRenderer_.Render(out.Surfaces);
        if (webLeftActive_) {
            webBeamLeftRenderer_.Render(out.Surfaces);
        }
        if (webRightActive_) {
            webBeamRightRenderer_.Render(out.Surfaces);
        }
''',
"web beam rendering")

replace_once(
'''        sceneRenderer_.Shutdown();
''',
'''        sceneRenderer_.Shutdown();
        webBeamLeftRenderer_.Shutdown();
        webBeamRightRenderer_.Shutdown();
''',
"web renderer shutdown")

replace_once(
'''     OVRFW::GeometryBuilder sceneGeometry_;
     OVRFW::GeometryRenderer sceneRenderer_;''',
'''     OVRFW::GeometryBuilder sceneGeometry_;
     OVRFW::GeometryRenderer sceneRenderer_;
     OVRFW::GeometryRenderer webBeamLeftRenderer_;
     OVRFW::GeometryRenderer webBeamRightRenderer_;
     bool webLeftActive_{false};
     bool webRightActive_{false};''',
"web renderer members")

replace_once(
'''    XrAction actionGrabRelease_{XR_NULL_HANDLE};
    XrAction actionHandsDrop_{XR_NULL_HANDLE};''',
'''    XrAction actionGrabRelease_{XR_NULL_HANDLE};
    XrAction actionWebShootLeft_{XR_NULL_HANDLE};
    XrAction actionWebShootRight_{XR_NULL_HANDLE};
    XrAction actionHandsDrop_{XR_NULL_HANDLE};''',
"web action members")

p.write_text(s)
print("Applied Web of Shadows trigger actions and controller-aim web ray visuals.")
