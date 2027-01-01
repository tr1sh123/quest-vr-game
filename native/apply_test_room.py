#!/usr/bin/env python3
"""Patch Meta's XrInput sample to render the original Web of Shadows training room."""
from pathlib import Path

p = Path(__import__("os").environ["RUNNER_TEMP"]) / "Meta-OpenXR-SDK/Samples/XrSamples/XrInput/Src/main.cpp"
s = p.read_text()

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

        if (!sceneRenderer_.Init(sceneGeometry_.ToGeometryDescriptor())) {
            ALOG("Web of Shadows training room geometry init failed.");
            return false;
        }

        //  --- UI setup
        CreateSampleDescriptionPanel();"""
s = s.replace(init_anchor, scene_init)

old_render = """        ui_.Render(in, out);
        toolRenderer_.Render(out.Surfaces);
        cubeRenderer_.Render(out.Surfaces);
        templateCubeRenderer_.Render(out.Surfaces);"""
assert s.count(old_render) == 1, "Meta sample render anchor changed; refusing unsafe patch."
s = s.replace(old_render, """        sceneRenderer_.Render(out.Surfaces);""")

member_anchor = "    OVRFW::GeometryRenderer toolRenderer_;"
assert s.count(member_anchor) == 1, "Meta sample renderer member anchor changed."
s = s.replace(member_anchor, member_anchor + """
     OVRFW::GeometryBuilder sceneGeometry_;
     OVRFW::GeometryRenderer sceneRenderer_;""")

shutdown_anchor = "        cursorBeamRenderer_.Shutdown();"
assert s.count(shutdown_anchor) == 1
s = s.replace(shutdown_anchor, shutdown_anchor + "\n        sceneRenderer_.Shutdown();")

p.write_text(s)
print("Applied original Web of Shadows room: floor grid, perimeter lighting, traversal blocks, target wall.")
