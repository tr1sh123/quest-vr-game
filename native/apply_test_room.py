#!/usr/bin/env python3
"""Patch Meta's XrInput sample to render the original Web of Shadows training room."""
from pathlib import Path

p = Path(__import__("os").environ["RUNNER_TEMP"]) / "Meta-OpenXR-SDK/Samples/XrSamples/XrInput/Src/main.cpp"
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

init_anchor = "        //  --- UI setup\n        CreateSampleDescriptionPanel();"
assert s.count(init_anchor) == 1, "Meta sample init anchor changed; refusing unsafe patch."
scene_init = r"""        // --- Web of Shadows original training room
        // Geometry is static and deliberately low-poly for Quest 2 performance.
        auto addRoomBox = [this](float x, float y, float z, float sx, float sy, float sz,
                                 const OVR::Vector4f& color) {
            const OVR::Matrix4f transform =
                OVR::Matrix4f::Translation(x, y, z) * OVR::Matrix4f::Scaling(sx, sy, sz);
            sceneGeometry_.Add(
                OVRFW::BuildUnitCubeDescriptor(),
                OVRFW::GeometryBuilder::kInvalidIndex,
                color,
                transform);
        };
        const OVR::Vector4f floorColor{0.035f, 0.045f, 0.075f, 1.0f};
        const OVR::Vector4f wallColor{0.055f, 0.065f, 0.105f, 1.0f};
        const OVR::Vector4f cyanColor{0.0f, 0.72f, 0.95f, 1.0f};
        const OVR::Vector4f redColor{0.85f, 0.035f, 0.11f, 1.0f};
        const OVR::Vector4f platformColor{0.12f, 0.14f, 0.20f, 1.0f};

        // Ten-metre training floor; local space origin is approximately eye height.
        addRoomBox(0.0f, -1.62f, -4.5f, 5.0f, 0.12f, 5.0f, floorColor);
        addRoomBox(0.0f, 1.2f, -9.45f, 5.0f, 2.8f, 0.12f, wallColor);
        addRoomBox(-4.95f, 1.2f, -4.5f, 0.12f, 2.8f, 5.0f, wallColor);
        addRoomBox(4.95f, 1.2f, -4.5f, 0.12f, 2.8f, 5.0f, wallColor);

        // Cyan floor grid and perimeter strips.
        for (int i = -4; i <= 4; ++i) {
            addRoomBox(static_cast<float>(i), -1.548f, -4.5f, 0.012f, 0.008f, 4.8f,
                       {0.0f, 0.22f, 0.31f, 1.0f});
            addRoomBox(0.0f, -1.547f, -4.5f + static_cast<float>(i), 4.8f, 0.008f, 0.012f,
                       {0.0f, 0.22f, 0.31f, 1.0f});
        }
        addRoomBox(0.0f, -1.50f, -9.25f, 4.6f, 0.035f, 0.025f, cyanColor);
        addRoomBox(-4.72f, 0.0f, -4.5f, 0.025f, 2.3f, 4.7f, redColor);
        addRoomBox(4.72f, 0.0f, -4.5f, 0.025f, 2.3f, 4.7f, cyanColor);

        // Traversal blocks and raised landing platforms.
        addRoomBox(-2.4f, -1.15f, -3.2f, 0.8f, 0.8f, 0.8f, platformColor);
        addRoomBox(2.25f, -1.15f, -5.1f, 0.9f, 0.8f, 0.9f, platformColor);
        addRoomBox(0.0f, -0.92f, -7.1f, 1.3f, 1.25f, 1.3f, platformColor);
        addRoomBox(-2.4f, -0.72f, -3.2f, 0.82f, 0.035f, 0.82f, redColor);
        addRoomBox(2.25f, -0.72f, -5.1f, 0.92f, 0.035f, 0.92f, cyanColor);
        addRoomBox(0.0f, -0.27f, -7.1f, 1.32f, 0.035f, 1.32f, cyanColor);

        // A simple target wall with a bright central marker.
        addRoomBox(0.0f, 0.35f, -9.25f, 1.25f, 0.035f, 0.035f, redColor);
        addRoomBox(0.0f, 0.35f, -9.25f, 0.035f, 1.25f, 0.035f, cyanColor);
        addRoomBox(0.0f, 0.35f, -9.18f, 0.22f, 0.22f, 0.08f, redColor);

        sceneRenderer_.Init(sceneGeometry_.ToGeometryDescriptor());

        //  --- UI setup
        CreateSampleDescriptionPanel();"""
s = s.replace(init_anchor, scene_init)

old_render = """        ui_.Render(in, out);
        toolRenderer_.Render(out.Surfaces);
        cubeRenderer_.Render(out.Surfaces);
        templateCubeRenderer_.Render(out.Surfaces);"""
assert s.count(old_render) == 1, "Meta sample render anchor changed; refusing unsafe patch."
s = s.replace(old_render, """        sceneRenderer_.Render(out.Surfaces);""")

# Keep controller tracking and trigger input active, but hide the sample's
# floating controller meshes and tracked-hand skeleton.
replace_once("                controllerRenderL_.Render(out.Surfaces);",
             "                // Hidden: Web of Shadows first-person view.", "hide left controller visual")
replace_once("                controllerRenderR_.Render(out.Surfaces);",
             "                // Hidden: Web of Shadows first-person view.", "hide right controller visual")
replace_once("                    handJointRenderersR_[i].Render(out.Surfaces);",
             "                    // Hidden: use controller tracking without sample hand meshes.", "hide right hand visual")
replace_once("                    handJointRenderersL_[i].Render(out.Surfaces);",
             "                    // Hidden: use controller tracking without sample hand meshes.", "hide left hand visual")
replace_once("        cursorBeamRenderer_.Render(in, out);",
             "        // Hidden: Web of Shadows uses its own web visuals.", "hide sample cursor beam")


member_anchor = "    OVRFW::GeometryRenderer toolRenderer_;"
assert s.count(member_anchor) == 1, "Meta sample renderer member anchor changed."
s = s.replace(member_anchor, member_anchor + """
     OVRFW::GeometryBuilder sceneGeometry_;
     OVRFW::GeometryRenderer sceneRenderer_;""")

shutdown_anchor = "        cursorBeamRenderer_.Shutdown();"
assert s.count(shutdown_anchor) == 1
s = s.replace(shutdown_anchor, shutdown_anchor + "\n        sceneRenderer_.Shutdown();")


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

        // Procedural first-person glove meshes: palm + two articulated segments
        // for each finger and thumb. The geometry stays lightweight for Quest 2.
        auto initHand = [](std::vector<OVRFW::GeometryRenderer>& parts) {
            parts.reserve(11);
            for (int i = 0; i < 11; ++i) {
                parts.emplace_back();
                // Rounded capsule segments give the glove a continuous, soft silhouette.
                parts.back().Init(OVRFW::BuildTesselatedCapsuleDescriptor(0.012f, 0.055f, 10, 7));
                parts.back().DiffuseColor = OVR::Vector4f(0.035f, 0.043f, 0.060f, 1.0f);
                parts.back().AmbientLightColor = OVR::Vector3f(0.22f, 0.24f, 0.30f);
            }
        };
        initHand(webHandPartsLeft_);
        initHand(webHandPartsRight_);

        // Each web is a fan of fine silk filaments, not one solid rectangular laser.
        auto initWebStrands = [](std::vector<OVRFW::GeometryRenderer>& strands) {
            const OVR::Vector4f colors[] = {
                {0.98f,0.99f,1.0f,1.0f}, {0.82f,0.88f,0.98f,1.0f},
                {1.0f,1.0f,1.0f,1.0f}, {0.76f,0.83f,0.94f,1.0f},
                {0.96f,0.98f,1.0f,1.0f}, {0.86f,0.91f,1.0f,1.0f},
                {1.0f,1.0f,1.0f,1.0f}
            };
            for (int i = 0; i < 7; ++i) {
                strands.emplace_back();
                strands.back().Init(OVRFW::BuildUnitCubeDescriptor());
                strands.back().DiffuseColor = colors[i];
                strands.back().SetScale({0.0012f + (i % 3) * 0.00035f,
                                         0.0012f + (i % 2) * 0.00025f, 0.001f});
            }
        };
        initWebStrands(webBeamLeftStrands_);
        initWebStrands(webBeamRightStrands_);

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
        const bool leftPressed = webLeftState.isActive && webLeftState.currentState;
        const bool rightPressed = webRightState.isActive && webRightState.currentState;

        // Static room collision volumes. Trigger-down latches the nearest surface;
        // trigger-up releases it. Anchors are stored in the OpenXR reference space.
        auto rayBox = [](const OVR::Vector3f& o, const OVR::Vector3f& d,
                         const OVR::Vector3f& lo, const OVR::Vector3f& hi, float& hit) {
            float nearT = 0.0f, farT = 12.0f;
            const float ov[3] = {o.x,o.y,o.z}, dv[3] = {d.x,d.y,d.z};
            const float mn[3] = {lo.x,lo.y,lo.z}, mx[3] = {hi.x,hi.y,hi.z};
            for (int a=0; a<3; ++a) {
                if (fabsf(dv[a]) < 0.00001f) {
                    if (ov[a] < mn[a] || ov[a] > mx[a]) return false;
                } else {
                    float t1=(mn[a]-ov[a])/dv[a], t2=(mx[a]-ov[a])/dv[a];
                    if (t1>t2) { float tmp=t1; t1=t2; t2=tmp; }
                    nearT=fmaxf(nearT,t1); farT=fminf(farT,t2);
                    if (nearT>farT) return false;
                }
            }
            hit=nearT; return nearT<=12.0f;
        };
        auto findWebAnchor = [&](const XrSpaceLocation& loc, OVR::Vector3f& anchor) {
            if (!(loc.locationFlags & XR_SPACE_LOCATION_POSITION_VALID_BIT) ||
                !(loc.locationFlags & XR_SPACE_LOCATION_ORIENTATION_VALID_BIT)) return false;
            const OVR::Posef pose=FromXrPosef(loc.pose);
            const OVR::Vector3f origin=pose.Translation;
            OVR::Vector3f dir=pose.Transform({0.0f,0.0f,-1.0f})-origin;
            const float mag=sqrtf(dir.x*dir.x+dir.y*dir.y+dir.z*dir.z);
            if (mag<0.0001f) return false;
            dir=dir*(1.0f/mag);
            struct Surface { OVR::Vector3f lo,hi; };
            const Surface surfaces[] = {
                {{-5.0f,-1.68f,-9.5f},{5.0f,-1.56f,0.5f}},
                {{-5.0f,-1.6f,-9.57f},{5.0f,4.0f,-9.33f}},
                {{-5.07f,-1.6f,-9.5f},{-4.83f,4.0f,0.5f}},
                {{4.83f,-1.6f,-9.5f},{5.07f,4.0f,0.5f}},
                {{-2.8f,-1.55f,-4.0f},{-2.0f,-0.75f,-2.4f}},
                {{1.8f,-1.55f,-6.0f},{2.7f,-0.75f,-4.2f}},
                {{-0.65f,-1.55f,-7.75f},{0.65f,0.35f,-6.45f}}
            };
            float nearest=12.0f; bool found=false;
            for (const auto& surface:surfaces) {
                float t=0.0f;
                if (rayBox(origin,dir,surface.lo,surface.hi,t) && t>0.08f && t<nearest) {
                    nearest=t; found=true;
                }
            }
            if (found) anchor=origin+dir*nearest;
            return found;
        };
        auto updateWeb = [&](std::vector<OVRFW::GeometryRenderer>& strands, const XrSpaceLocation& loc,
                             bool pressed, bool& attached, OVR::Vector3f& anchor,
                             OVR::Vector3f& shotOrigin, OVR::Vector3f& shotForward,
                             float& pullback) {
            if (!pressed) {
                attached=false;
                pullback=0.0f;
            } else if (!attached) {
                attached=findWebAnchor(loc,anchor);
                if (attached) {
                    const OVR::Posef shotPose=FromXrPosef(loc.pose);
                    shotOrigin=shotPose.Translation;
                    shotForward=shotPose.Transform({0.0f,0.0f,-1.0f})-shotOrigin;
                    const float f=sqrtf(shotForward.x*shotForward.x+
                                        shotForward.y*shotForward.y+shotForward.z*shotForward.z);
                    if (f>0.0001f) shotForward=shotForward*(1.0f/f);
                    pullback=0.0f;
                }
            }
            if (attached && (loc.locationFlags & XR_SPACE_LOCATION_POSITION_VALID_BIT) &&
                (loc.locationFlags & XR_SPACE_LOCATION_ORIENTATION_VALID_BIT)) {
                const OVR::Posef pose=FromXrPosef(loc.pose);
                // Only backward controller travel along the original shot axis charges
                // the slingshot. Forward and sideways hand motion do not add stretch.
                const OVR::Vector3f handBack=shotOrigin-pose.Translation;
                const float backward=handBack.x*shotForward.x+
                                     handBack.y*shotForward.y+
                                     handBack.z*shotForward.z;
                pullback=fminf(3.0f,fmaxf(0.0f,backward));
                const OVR::Vector3f pulledHand=shotOrigin-shotForward*pullback;
                const OVR::Vector3f delta=anchor-pulledHand;
                const float len=sqrtf(delta.x*delta.x+delta.y*delta.y+delta.z*delta.z);
                // Build a stable frame around the tether direction so each silk
                // filament stays parallel, with a tiny natural spread and taper.
                OVR::Vector3f dir = delta * (1.0f / fmaxf(len, 0.0001f));
                OVR::Vector3f side(-dir.y, dir.x, 0.0f);
                float sideLen = sqrtf(side.x*side.x + side.y*side.y + side.z*side.z);
                if (sideLen < 0.001f) side = OVR::Vector3f(1.0f,0.0f,0.0f);
                else side = side * (1.0f / sideLen);
                OVR::Vector3f up(
                    dir.y*side.z - dir.z*side.y,
                    dir.z*side.x - dir.x*side.z,
                    dir.x*side.y - dir.y*side.x);
                float qx = dir.y;
                float qy = -dir.x;
                float qz = 0.0f;
                float qw = 1.0f - dir.z;
                float qlen = sqrtf(qx*qx + qy*qy + qz*qz + qw*qw);
                if (qlen < 0.0001f) {
                    qx = 1.0f; qy = 0.0f; qz = 0.0f; qw = 0.0f; qlen = 1.0f;
                }
                const OVR::Quatf beamRotation(qx/qlen, qy/qlen, qz/qlen, qw/qlen);
                const float strandOffsets[7] = {-0.0040f,-0.0025f,-0.0010f,0.0f,0.0010f,0.0025f,0.0040f};
                for (int i=0; i<7; ++i) {
                    OVR::Posef beam = pose;
                    const float offset = strandOffsets[i] * fminf(1.0f, len * 0.35f);
                    beam.Translation = pulledHand + delta*0.5f + side*offset + up*(offset*0.30f);
                    beam.Rotation = beamRotation;
                    strands[i].SetPose(beam);
                    const float endTaper = (i==0 || i==6) ? 0.72f : 1.0f;
                    strands[i].SetScale({(0.0012f + (i%3)*0.00035f)*endTaper,
                                         (0.0012f + (i%2)*0.00025f)*endTaper,
                                         fmaxf(len,0.001f)});
                    strands[i].Update();
                }
            } else {
                for (auto& strand : strands) strand.SetScale({0.001f,0.001f,0.001f});
            }
        };
        updateWeb(webBeamLeftStrands_,locationCubeAimLeft_,leftPressed,
                  webLeftAttached_,webLeftAnchor_,webLeftShotOrigin_,webLeftShotForward_,webLeftPullback_);
        updateWeb(webBeamRightStrands_,locationCubeAimRight_,rightPressed,
                  webRightAttached_,webRightAnchor_,webRightShotOrigin_,webRightShotForward_,webRightPullback_);

        const auto gripLeftState = GetActionStateBoolean(actionGrabRelease_, leftHandPath_);
        const auto gripRightState = GetActionStateBoolean(actionGrabRelease_, rightHandPath_);
        const bool leftGrip = gripLeftState.isActive && gripLeftState.currentState;
        const bool rightGrip = gripRightState.isActive && gripRightState.currentState;
        auto updateHandMesh = [](std::vector<OVRFW::GeometryRenderer>& parts,
                                 const XrSpaceLocation& gripLocation,
                                 bool shootingPose, bool gripping, float side,
                                 float& smoothedGrip) {
            if (!(gripLocation.locationFlags & XR_SPACE_LOCATION_POSITION_VALID_BIT) ||
                !(gripLocation.locationFlags & XR_SPACE_LOCATION_ORIENTATION_VALID_BIT)) return;
            OVR::Posef handPose = FromXrPosef(gripLocation.pose);
            // The controller grip pose points the glove away from the player in this
            // sample. Flip its local facing axis so the palm is visible to the wearer.
            handPose.Rotation = handPose.Rotation *
                OVR::Quatf::FromRotationVector({0.0f, OVR::DegreeToRad(180.0f), 0.0f});
            const float targetGrip = gripping ? 1.0f : 0.0f;
            // Smooth the grip transition over multiple frames instead of snapping.
            smoothedGrip += (targetGrip - smoothedGrip) * 0.20f;
            auto placePart = [&](int index, const OVR::Vector3f& localPosition,
                                 const OVR::Vector3f& scale, const OVR::Vector3f& bend) {
                OVR::Posef partPose = handPose;
                partPose.Translation = handPose.Transform(localPosition);
                const bool isPalm = (index == 0);
                const OVR::Vector3f capsuleAlign = isPalm
                    ? OVR::Vector3f(0.0f, 0.0f, OVR::DegreeToRad(90.0f))
                    : OVR::Vector3f(OVR::DegreeToRad(90.0f) + bend.x, 0.0f, 0.0f);
                partPose.Rotation = handPose.Rotation *
                    OVR::Quatf::FromRotationVector(capsuleAlign);
                parts[index].SetPose(partPose);
                parts[index].SetScale(scale);
                parts[index].Update();
            };

            // Palm sits just behind the finger roots.
            placePart(0, {0.0f, 0.0f, 0.025f}, {1.75f, 0.72f, 1.45f}, {0,0,0});
            const float fingerX[4] = {-0.029f, -0.010f, 0.010f, 0.029f};
            for (int finger = 0; finger < 4; ++finger) {
                float curl = shootingPose && !gripping && (finger == 1 || finger == 2)
                    ? 0.92f : 0.10f;
                curl = curl + (1.0f - curl) * smoothedGrip;
                const float x = fingerX[finger];
                const float bend = curl * 0.95f;
                placePart(1 + finger * 2,
                    {x, -0.003f * curl, -0.018f + 0.004f * curl},
                    {0.52f, 0.62f, 0.52f}, {bend * 0.45f, 0, 0});
                placePart(2 + finger * 2,
                    {x, -0.014f * curl, -0.047f + 0.025f * curl},
                    {0.44f, 0.56f, 0.44f}, {bend, 0, 0});
            }

            // Thumb opens out for the web-shoot gesture, then folds across the
            // palm as the player squeezes to hold the web.
            const float thumbCurl = smoothedGrip;
            placePart(9, {side * (0.038f - 0.008f * thumbCurl), -0.003f,
                          0.010f + 0.010f * thumbCurl},
                      {0.62f, 0.62f, 0.62f},
                      {0.25f + 0.65f * thumbCurl, -side * (0.55f - 0.25f * thumbCurl), 0});
            placePart(10, {side * (0.052f - 0.020f * thumbCurl), -0.012f,
                           -0.008f + 0.018f * thumbCurl},
                      {0.50f, 0.54f, 0.50f},
                      {0.55f + 0.55f * thumbCurl, -side * (0.75f - 0.30f * thumbCurl), 0});
        };
        updateHandMesh(webHandPartsLeft_, locationGripLeft_, leftPressed, leftGrip, -1.0f, webHandGripLeft_);
        updateHandMesh(webHandPartsRight_, locationGripRight_, rightPressed, rightGrip, 1.0f, webHandGripRight_);

        webLeftWasPressed_=leftPressed; webRightWasPressed_=rightPressed;
        webLeftActive_=webLeftAttached_; webRightActive_=webRightAttached_;

        // It is also possible to use xrLocateSpace between action spaces''',
"web trigger state and ray update")

# Add both beams to the render pass.
replace_once(
'''        sceneRenderer_.Render(out.Surfaces);
''',
'''        sceneRenderer_.Render(out.Surfaces);
        if (webLeftActive_) {
            for (auto& strand : webBeamLeftStrands_) strand.Render(out.Surfaces);
        }
        if (webRightActive_) {
            for (auto& strand : webBeamRightStrands_) strand.Render(out.Surfaces);
        }
        if (locationGripLeft_.locationFlags & XR_SPACE_LOCATION_POSITION_VALID_BIT) {
            for (auto& part : webHandPartsLeft_) part.Render(out.Surfaces);
        }
        if (locationGripRight_.locationFlags & XR_SPACE_LOCATION_POSITION_VALID_BIT) {
            for (auto& part : webHandPartsRight_) part.Render(out.Surfaces);
        }
''',
"web beam rendering")

replace_once(
'''        sceneRenderer_.Shutdown();
''',
'''        sceneRenderer_.Shutdown();
        for (auto& strand : webBeamLeftStrands_) strand.Shutdown();
        for (auto& strand : webBeamRightStrands_) strand.Shutdown();
        for (auto& part : webHandPartsLeft_) part.Shutdown();
        for (auto& part : webHandPartsRight_) part.Shutdown();
''',
"web renderer shutdown")

replace_once(
'''     OVRFW::GeometryBuilder sceneGeometry_;
     OVRFW::GeometryRenderer sceneRenderer_;''',
'''     OVRFW::GeometryBuilder sceneGeometry_;
     OVRFW::GeometryRenderer sceneRenderer_;
     std::vector<OVRFW::GeometryRenderer> webBeamLeftStrands_;
     std::vector<OVRFW::GeometryRenderer> webBeamRightStrands_;
     std::vector<OVRFW::GeometryRenderer> webHandPartsLeft_;
     std::vector<OVRFW::GeometryRenderer> webHandPartsRight_;
     float webHandGripLeft_{0.0f};
     float webHandGripRight_{0.0f};
     bool webLeftActive_{false};
     bool webRightActive_{false};
     bool webLeftWasPressed_{false};
     bool webRightWasPressed_{false};
     bool webLeftAttached_{false};
     bool webRightAttached_{false};
     OVR::Vector3f webLeftAnchor_{0.0f,0.0f,0.0f};
     OVR::Vector3f webRightAnchor_{0.0f,0.0f,0.0f};
     OVR::Vector3f webLeftShotOrigin_{0.0f,0.0f,0.0f};
     OVR::Vector3f webRightShotOrigin_{0.0f,0.0f,0.0f};
     OVR::Vector3f webLeftShotForward_{0.0f,0.0f,-1.0f};
     OVR::Vector3f webRightShotForward_{0.0f,0.0f,-1.0f};
     float webLeftPullback_{0.0f};
     float webRightPullback_{0.0f};''',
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
print("Applied Web of Shadows training room and controller trigger ray prototype.")
