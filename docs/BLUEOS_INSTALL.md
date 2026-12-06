# BlueOS installation and first setup

## Supported candidate deployment

Use a 64-bit BlueOS host (ARM64 Raspberry Pi 4/5 or compatible ARM64 companion; x86-64 for development) with Linux 5.1 or newer. The heartbeat receiver requires Linux kernel receive timestamps and blocks output if they are unavailable. The default container supports RTSP, HTTP MJPEG and explicitly mapped USB/V4L2 devices. It does not bundle Raspberry Pi libcamera/Picamera2, GPU acceleration or 32-bit ARM support. BlueOS 1.4 or newer provides the documented relative-path extension interface; validate the actual BlueOS release in the commissioning record.

The image is a release candidate. No aircraft receives an automatic installation, configuration change, arming command or flight-mode command.

## 1. Obtain a tested image

Open the repository's **Actions → Validate and package BlueOS extension** workflow for the exact desired commit. Require successful Python, both container jobs and manifest publication. The image is:

```
ghcr.io/wingxtra-aerospace/wingxtra-de-precision-landing:sha-<full-40-character-commit-sha>
```

The image tag is tied to that commit; do not guess a version tag. A workflow run for a `v*` git tag also publishes the version without its `v` (e.g. `1.0.0-rc.4`); the FlightOS extension store installs those. The tag build fails unless the Dockerfile's `version` labels match the tag, so update them before tagging. The workflow also provides `blueos-image-arm64` and `blueos-image-amd64` artifacts with Docker image archives. If GHCR access is denied, the repository owner must make the new package public or configure registry authentication; package visibility is separate from repository visibility.

An alternative is to build on the target architecture and publish to your own registry:

```bash
docker build --target test -t wingxtra-pl-test .
docker build --target final -t YOUR_REGISTRY/wingxtra-pl:1.0.0-rc.4 .
docker push YOUR_REGISTRY/wingxtra-pl:1.0.0-rc.4
```

For an offline bench machine, load the workflow's matching architecture archive with `docker load -i wingxtra-pl-arm64.tar.gz`. This gives a local `wingxtra-pl:arm64` image; it is not an automatic Bazaar listing. The extension can then be run locally with the network and volume settings below, or pushed to an accessible registry for the BlueOS manager.

## 2. Add the extension

In BlueOS **Extensions → Installed**, use the manual add option. Enter the image registry/repository and the exact commit tag. If the manager asks for permissions/settings, use the complete [blueos-permissions.json](../blueos-permissions.json).

The settings use host networking, TCP port **8077**, a persistent bind mount, a two-core CPU limit and 1 GiB memory limit. They do not request privileged mode, the Docker socket, the whole `/dev` tree or a flight-controller serial device. Allow headroom for BlueOS and video processing; adjust the deployment only after measuring load.

Persistent host directory:

```
/usr/blueos/extensions/wingxtra-precision-landing
```

The service should appear as **Wingxtra Precision Landing** in the BlueOS sidebar. Direct access is `http://<companion-ip>:8077/`. BlueOS 1.4+ can proxy it at `/extensionv2/wingxtraprecisionlanding/`. If port 8077 is already occupied, resolve that collision before installation; the image, health check and metadata consistently use that port.

The interface is intended for the trusted BlueOS vehicle network. It has no public-internet authentication service. Keep network access restricted to authorized operators; remote access should use the existing authenticated BlueOS/VPN path.

## 3. Give the camera one owner

Each camera has exactly one owner. Either this extension opens the camera directly (USB or Raspberry Pi camera), or another service owns it and this extension consumes its stream (Ethernet gimbal cameras, shared cameras). Calibration and landing use the identical source, resolution, fixed focus and lens settings.

The extension can open local cameras itself: it binds `/dev` and `/run/udev` (read-only) but may only use video4linux (major 81), media controller (237) and DMA-heap (252) character devices. All capabilities stay dropped. The media and DMA-heap majors are the Raspberry Pi kernel's current values and are assigned dynamically; if a kernel changes them, the Pi camera fails to open with a clear error and the rules need updating.

- **RTSP:** set `rtsp` and the actual stream URL, e.g. `rtsp://127.0.0.1:8554/landing`. That example is not a stream automatically created by BlueOS. The container requests TCP transport and low-buffer decoding.
- **HTTP MJPEG:** set `mjpeg` and an actual continuous MJPEG stream URL. A JPEG snapshot URL is not sufficient.
- **USB:** choose `v4l2`, source `/dev/videoN`. No other service (for example the BlueOS video manager) may stream the same device. Frames are timed from the kernel's capture-buffer timestamp. A reconnect that changes the device path needs setup correction; stable device identity is part of commissioning.
- **Raspberry Pi CSI:** choose `picamera2`, source `0` for the first camera. The arm64 image carries Picamera2/libcamera from the Raspberry Pi archive. Frames are timed from the sensor's exposure timestamp, and auto-exposure prefers short exposures to limit motion blur. Not yet bench-tested with a CSI camera; commission it before flight.

Set the camera identity, fixed focus profile, delivered width and height in **Camera & mount**. Frames with a different resolution are rejected; the detector never silently rescales intrinsics. Preview is resized only for display.

Network image timestamps are local decode receipt times; only USB and Pi camera frames carry a capture timestamp. They cannot reveal camera-side buffering, a frozen image repeatedly encoded as new frames, or hidden stream delay. Measure end-to-end exposure-to-output latency on the actual camera and verify the installed video pipeline under load.

## 4. MAVLink endpoint

BlueOS must remain the only owner of the flight-controller serial/USB link. On start and after each saved configuration, the extension adds a UDP **client/output** endpoint named **Wingxtra Precision Landing** with destination **127.0.0.1:14771** (its listen port) to the FlightOS/BlueOS MAVLink router, and the Connection tab shows whether that worked. The extension listens there and replies to the source endpoint of valid incoming autopilot heartbeats. Do not configure both sides as passive UDP servers.

To manage the endpoint yourself, set **Add the router endpoint automatically** to Off and add it in **MAVLink Endpoints**.

In this extension's **Connection** tab:

| Field | Default | Meaning |
|---|---:|---|
| Output transport | UDP | Standard MAVLink router integration |
| Listen address | 127.0.0.1 | Local host only |
| Listen port | 14771 | Dedicated extension endpoint |
| Allowed router host | 127.0.0.1 | Reject other source addresses |
| Autopilot system ID | 1 | Must equal the aircraft's MAVLink system ID |
| Extension component ID | 193 | Must be unique on that MAVLink system |
| Maximum output rate | 20 Hz | Actual rate also depends on fresh accepted images |
| Heartbeat timeout | 3 s | No target output after telemetry becomes stale |
| Restart mode | Stopped | Set publish only after commissioning |

The **Flight controller** card must show the correct connected/armed state. Confirm a bidirectional raw MAVLink path. The extension emits no GCS heartbeat, so it cannot keep a GCS failsafe artificially satisfied. Signed-only MAVLink links need the router to accept and handle this unsigned local stream appropriately; signing keys are not configured by this extension.

If DroneEngage runs on the same companion, connect it to a different BlueOS router endpoint. It must not compete for the physical serial port. Disable any other precision-landing extension or target-message generator. Prefer the UDP transport on BlueOS; the advanced [DataBus option](DATABUS_PORTS.md) is for a separately verified deployment.

## 5. Calibrate and verify the board

Start camera preview. In **Calibration**, download the chessboard, print it at 100%, attach it to a rigid flat backing, and measure a square. Enter inner-corner counts and the measured square size. Capture at least 15 different views, spanning at least four of the nine image regions, with varied distance and at least three tilted views. Click **Solve & save**.

The solver uses the actual numerical RMS returned by OpenCV. It accepts overall RMS at most 1 px and each view at most 2 px, plausible finite intrinsics and the required view diversity. A good fit does not prove correct physical scale or absence of video latency. Export `camera.json` for the aircraft record. This extension's exports and Landmark `camera_calibration.json` files are importable. A Landmark calibration is rescaled from its calibrated size to the configured resolution, and is refused unless the aspect ratio matches: use a full-sensor camera mode (for the IMX219, 1640×1232 or 820×616), since a cropped mode needs a new calibration. Legacy `camera.yaml` and other extensions' NPZ files require a new calibration session.

In **Landing board**, import the exact physical board's JSON. The supplied board is an example from the original repository. `object_points` in metres are authoritative; verify printed detection-corner distances with a ruler. The exported SVG is to scale, but the print dialogue must preserve that scale. Large boards may require a larger paper size. Place the board's common `(0,0,0)` origin at the desired touchdown point.

Several layouts can be active at once, for example an A4 sheet for the final metres and a large ground pattern for higher altitudes: select several JSON files when importing, which stores them as `{"layouts": [...]}`. Tag IDs must be unique across layouts. Each frame solves the layout whose detected tag is nearest the image centre and sends that layout's `target_num`. Tags may be up to 10 m wide and coordinates up to 20 m from the origin. The printable SVG shows one layout at a time (`api/board.svg?layout=N`).

## 6. Configure ArduPilot and commission

For the supported ArduCopter companion backend, enable `PLND_ENABLED=1` and select `PLND_TYPE=1` (MAVLink). Reboot if required by the installed firmware. Verify these meanings on the actual firmware. The service sends only measurements; it does not write parameters.

The service already applies the complete camera-to-BODY_FRD rotation. Keep `PLND_YAW_ALIGN=0` and the downward/default `PLND_ORIENT=25` where that parameter is exposed by the installed firmware; an additional rotation would rotate the vector twice. Enter the physical camera lever arm in `PLND_CAM_POS_X/Y/Z`. Review the installed firmware's estimator, latency, acquisition, loss/retry and descent behavior. Verify these meanings on the exact firmware and follow [COMMISSIONING.md](COMMISSIONING.md) before operational flight or enabling publish-on-restart.

**Latency:** after publishing for a few seconds, the status shows `suggested_plnd_lag_s`, the median delay from frame capture to sending. Set `PLND_LAG` to it. ArduPilot corrects delay with this parameter rather than the message timestamp, so the extension does not use MAVLink TIMESYNC.

**Board range (optional):** with a fixed camera, `output.distance_sensor: true` also sends `DISTANCE_SENSOR` facing down, the distance along the aircraft's down axis to the board plane. To use it set `RNGFND1_TYPE=10` (MAVLink) and `RNGFND1_ORIENT=25`, with `RNGFND1_MIN`/`MAX` matching the quality distance limits. It only exists while the board is seen, so do not enable it alongside a real downward rangefinder, and verify the hand-over to the barometer on loss in SITL first.

**QuadPlane:** receiving this sensor's MAVLink message does not by itself
enable landing corrections. Use the versioned
[Wingxtra applet](../applets/README.md), not a second precision-landing applet,
and verify its upstream-compatible bindings against the exact ArduPlane build.
The extension does not write the flight controller's SD/eMMC filesystem or
change parameters. Copy the Lua file to `APM/scripts` only during a controlled,
disarmed setup, restart the controller, verify the `WXPL: Loaded` message and
then complete the applicable SITL/bench cases before flight. Fixed mode uses
`WXPL_CAM_MODE=0`; gimbal mode uses `1` and requires the ownership/attitude
checks documented in [camera modes](CAMERA_MODES.md).

After the first autopilot heartbeat, setup changes require a fresh disarmed heartbeat. Following an endpoint change, wait for telemetry on the new endpoint. If a wrong endpoint prevents recovery, stop work, physically verify the aircraft is disarmed on the bench, and correct persistent configuration or restart the extension there. Restart is not a way to bypass an armed-state lock during flight.

Reference: [BlueOS extension packaging and web interface](https://blueos.cloud/docs/stable/development/extensions/), [ArduPilot precision landing](https://ardupilot.org/copter/docs/precision-landing-and-loiter.html), [MAVLink landing target](https://mavlink.io/en/services/landing_target.html).
