# 1.0.0-rc.5 — BlueOS theme, NV10 preset and automatic router endpoint

- The extension adds its own UDP endpoint to the FlightOS/BlueOS MAVLink router, so the manual MAVLink
  Endpoints step is no longer needed. The Connection tab shows the result and can turn it off.
- Gimbal camera preset for the SIYI NV10 through the FlightOS SIYI extension's RTSP relay, which shares one camera
  connection. Read directly, the NV10 stalled for up to 2 s; through the relay it ran 40 s with no drop-outs.
- The settings page uses the BlueOS colours of the community precision landing extension: blue page, white
  cards, Arial. The multi-tab layout is unchanged.

# 1.0.0-rc.4 — camera and resolution pickers

- Camera settings list detected USB and Pi cameras and their supported resolutions as optional dropdowns;
  manual source and size entry still work. Picamera2 is labelled "Raspberry Pi camera (CSI)".

# 1.0.0-rc.3 — camera sources, multi-layout targets and fixed/gimbal modes

- One container serves Ethernet/RTSP, USB (V4L2) and Raspberry Pi CSI cameras (Picamera2), with capture-time
  timestamps and the required device permissions (D13).
- Multi-tag pose: one planar solve over all tags, dropping the worst whole tag until consistent, replacing
  corner RANSAC that rejected good tags on tilted views (D12).
- Detection downscales adaptively for large tags and refines corners at full resolution (D14).
- Several board layouts at once with per-layout `target_num`; layout choice uses the well-resolved tag nearest
  the image centre. Landmark-format board and camera-calibration imports (D15, D17).
- Status suggests a `PLND_LAG`; optional board-derived `DISTANCE_SENSOR` for fixed cameras (D16).
- Simulated-camera regressions from 0.3 to 12 m. The image now uses pip OpenCV 4.10 instead of Debian's 4.6,
  which failed to decode large tags; corner refinement is sized to each tag (D17).

## Fixed/gimbal modes and QuadPlane applet


- Added editable connection presets for selected SIYI and XFRobot streams,
  explicit fixed/gimbal installation modes, and retained calibration binding to
  the actual source/lens/resolution rather than shipping assumed intrinsics.
- Added fail-closed `GIMBAL_DEVICE_ATTITUDE_STATUS` selection, frame matching,
  yaw-frame conversion, health/downward-envelope checks and BODY_FRD geometry.
- Added an attributed GPL-3.0-or-later Wingxtra QuadPlane applet with separate
  fixed/gimbal paths, optional downward pointing, measured-attitude gating and
  pre-navigation range/distance checks.
- This work is under review and is not yet SITL-, bench- or flight-qualified.

# 1.0.0-rc.2 — second review and failure-case fixes

- Post-merge packaging review: added the author email required by the [BlueOS manifest schema](https://github.com/BlueRobotics/BlueOS/blob/master/core/services/kraken/manifest/models.py), using the public contact on [Wingxtra's company page](https://wingxtra.com/company/). The previous author object failed upstream schema validation. Native container checks now inspect the built image's author metadata as well as startup and service registration. This corrects catalog metadata and does not change the landing engine.
- Fixed malformed board-corner imports returning HTTP 500, including scalar, object and overflowing integer inputs. Mixed corner winding is now rejected.
- Fixed mirrored printable tags for boards using y-down coordinates. Tests decode the actual SVG output for both axis conventions, including all ten original-board tags.
- Replaced application-read heartbeat timestamps with Linux kernel arrival timestamps. Expired queued packets and undrained telemetry backlogs cannot authorize output. UDP datagrams must contain complete MAVLink messages.
- Recheck telemetry immediately before setup edits and after slow camera shutdown/calibration solving. After any aircraft telemetry has been seen, setup requires a fresh disarmed heartbeat, including after endpoint changes.
- Made output initialization transactional. An unavailable DataBus transport cannot silently select raw UDP, and hostname resolution occurs before the output loop.
- Latch failed camera shutdowns, reject reopening until restart, clear frames on cleanup errors, and close telemetry during shutdown even if the camera driver fails.
- Expire stale preview responses; clear browser measurements and previews after a failed or stalled status request. Keep calibration controls locked while busy or setup is locked.
- Honor explicit empty/zero DataBus overrides so invalid values are rejected instead of silently ignored.
- Bumped candidate metadata and replaced the temporary-branch README URL. Added explicit Linux socket and QuadPlane integration requirements.

See [second review](SECOND_REVIEW.md) for findings, regression evidence and remaining aircraft validation.

# 1.0.0-rc.1 — corrected engine and BlueOS packaging

- Replaced the broken publisher's duplicate `CModule` definition and missing imports with an isolated, tested DataBus sender matching upstream framing.
- Replaced BODY_NED/zero-distance position messages with MAVLink 2 BODY_FRD, positive distance, valid quaternion, vision-fiducial type and persistent packet sequence.
- Corrected the default downward-camera axes. Camera offsets are applied once in the autopilot.
- Preserved true multi-tag/common-origin estimation and added robust fitting, whole-tag outlier rejection, cheirality, tag pixel size and reprojection checks.
- Replaced unconditional camera hardware imports with live-source adapters. No prerecorded file can accidentally become the selected flight input.
- Replaced last-seen/EMA behavior with explicit frame freshness, consecutive acquisition, motion consistency and loss reset. Rejected detections do not refresh a track.
- Added bidirectional router UDP integration and autopilot heartbeat supervision. No serial, GCS heartbeat, parameter, mode or arm command is emitted.
- Added validated configuration, atomic persistence, bounded diagnostic logs, controlled startup modes and a process-wide dry-run inhibit.
- Added a browser calibration workflow with diversity, numerical RMS and intrinsic checks, camera binding, export and matching import.
- Added a BlueOS interface, relative-path assets/API, service registration, container permissions, native AMD64/ARM64 CI and image archive/registry packaging.
- Replaced obsolete install scripts and calibration helper; documented migration and aircraft commissioning. The former native YAML camera file must be recalibrated into the new schema.

This is a release candidate, not a claim of flight qualification or a published Bazaar listing.
