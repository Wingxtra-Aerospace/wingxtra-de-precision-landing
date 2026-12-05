# Decisions and unresolved inputs

Last reviewed: 2026-09-14. Accepted architectural direction is not evidence of implementation or flight qualification. The latest explicit user instruction governs work scope.

## Decisions

| ID | Date | State | Decision and consequence |
|---|---|---|---|
| D01 | 2026-09-14 | Accepted direction | One shared vision/output core with explicit fixed-camera and gimbal-camera modes. Fixed mode must remain independent of gimbal telemetry; failure must not silently change modes. |
| D02 | 2026-09-14 | Accepted direction | Maintain a small Wingxtra QuadPlane applet adaptation in this repository. Keep vision/geometry on the companion and flight-control supervision on the FC. Pin upstream and review licensing before copying/releasing code. |
| D03 | 2026-09-14 | Accepted sequence | Validate fixed-camera integration first, then one gimbal in downward operation. Active search/tracking is deferred. |
| D04 | 2026-09-14 | User selected | CM4 8GB RAM / 32GB eMMC with Holybro Pixhawk 6X CM4 baseboard. This selects hardware; exact software/camera compatibility and performance remain unverified. |
| D05 | 2026-09-14 | Accepted constraint | Preserve a vision-derived target-distance path without an implicit additional rangefinder requirement. The aircraft's own navigation/altitude solution is still required. |
| D06 | 2026-09-14 | Superseded by D09 | Initial instruction limited work to planning and tracking. The later explicit implementation instruction is recorded without erasing this earlier scope boundary. |
| D07 | 2026-09-14 | Tracking direction | Update task status/evidence with each meaningful change. Use PR events to reconcile review/merge progress, with no autonomous flight-code changes, deployments or merges. |
| D08 | 2026-09-14 | Accepted boundary | Keep the current BODY_FRD position-output interface. Specify reference point, offsets, timing and downstream compensation before adding dynamic geometry. No gimbal quaternion in the target-orientation field. |
| D09 | 2026-09-14 | Implementation authorised | User explicitly authorised selectable fixed/gimbal camera support and a Wingxtra adaptation of the QuadPlane precision-landing applet. Implementation may proceed through review and software validation; SITL, bench, aircraft settings, deployment and flight qualification remain separate gates. |
| D10 | 2026-09-14 | Implemented; merged | Gimbal BODY_FRD conversion requires measured autopilot attitude plus the reported earth/heading frame. Reuse existing age/skew limits; clocks prime before use and require per-source progression. Duplicates/reordering do not renew samples; uint32 wrap must fit elapsed receive time plus the existing maximum packet age. Backwards clocks do not rebase automatically; a new telemetry session resets them. This is a software validity contract, not an aircraft recovery policy or measured exposure-time guarantee. Implemented in [PR #36, `176c9e0c3b761a158b88058049c0176d6bb68fe1`](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/commit/176c9e0c3b761a158b88058049c0176d6bb68fe1); device, timing and aircraft validation remain. |
| D11 | 2026-12-03 | User decided | Distribute the extension through the FlightOS-Extensions store from a public GHCR package. Private images need per-vehicle registry credentials that the extension manager does not retain across re-pulls. Stores list only semver tags, so `v*` git tags also publish `<version>`; `sha-<commit>` tags stay for traceability. |
| D12 | 2026-12-05 | Implemented; merged in PR #42 | Multi-tag pose uses one planar IPPE solve over all tags and drops whole tags, worst first, only when that solve fails the reprojection gates. Corner-level `solvePnPRansac` is removed: OpenCV samples it with EPnP, which is unreliable on a planar board and rejected consistent tags on tilted views, leaving no target in the final descent. The two-tag contradiction rule is kept. |
| D13 | 2026-12-05 | User decided; merged in PR #43 | Support Ethernet gimbal, USB and Raspberry Pi CSI cameras from the one container, superseding the earlier guidance to stream CSI cameras through a host service. The image adds Picamera2 on arm64 and the extension may use only video4linux, media and DMA-heap devices. Local cameras report capture timestamps: sensor exposure time for Picamera2, kernel buffer time for V4L2. |
| D14 | 2026-12-05 | Implemented; in review | Detection downscales the image (2× or 4×) while the largest visible tag keeps at least 5 px per tag cell, then refines corners on the full image. A downscaled frame with no detection is retried at full resolution in the same frame. Following the smallest tag instead was measured and rejected: on a mixed-size board it almost never downscales. |

## Open decisions and inputs

| ID | Required input / decision | Responsible role | Blocks | Resolution record required |
|---|---|---|---|---|
| O01 | Exact ArduPlane and intended ArduCopter builds; Pixhawk revision; scripting/precland features; BlueOS and ARM64 host versions | Integration | R01, F02/F05 firmware and integration acceptance | Versions/hashes, build options and verified Lua bindings. F01's scoped vendoring is complete; installed-firmware compatibility is not. If Copter is out of initial scope, record that explicitly. |
| O02 | Fixed camera and first gimbal model, firmware, lens, stream format and control/feedback protocol | Integration | R02; affected camera path | Capability report including actual attitude, timestamps, flags, IDs and optical geometry. A brand name alone is insufficient. |
| O03 | Landing accuracy limits, acquisition/descent envelope, light/wind/motion conditions and resource/timing budgets | Product + Flight test | R03; qualification | Numeric thresholds, measurement method and required repetitions. No assumed centimetre/FPS claims. |
| O04 | Acquisition timeout, target-loss response, operator override, transition/abort handling and final correction cutoff | Product + Flight test | R04, F03, G04 | Explicit state table for each intended mode; response when the CM4 or applet fails completely. |
| O05 | Camera exposure timing, gimbal/FC clock mapping, allowed interpolation/latency and unobservable frozen-frame limitations | Engineering | R05, G02 | Timing contract and measured error budget. Receipt timestamps alone do not settle this. |
| O06 | Sensor reference point and gimbal optical-centre movement; camera/FC offset settings and calibration migration | Engineering + Integration | R05, G03 | Transform diagrams/equations, measured offsets and proof that compensation is applied once. |
| O07 | Rangefinder-equipped versus vision-only deployment and the applet's altitude cutoff | Product + Integration | R04–R05, F03 | Supported variants and fallback behaviour; distinguish slant range from vertical height. |
| O08 | Proposed health/readiness channel between CM4 and FC | Engineering | R05, F03, G05 | Version, source identity, expiry, reboot handling and interpretation of missing data. Finalise before coding. |
| O09 | Distribution/licensing of the upstream-derived applet and reference datasets | Engineering/release owner | L01 distribution acceptance | F01 preserves upstream provenance/licence; review the intended distribution before release. No automatic MIT relicensing or inclusion of proprietary reference files. |
| O10 | Landmark source/image availability and successful reference recordings | User + Integration | REF01 only | Inventory, source availability, configuration and limits of comparison. |

## Change procedure

When resolving an open item, retain its ID, date, selected option, reason, evidence and affected task/test IDs. Mark a superseded decision as superseded and link its replacement; do not overwrite history. Reopen affected acceptance when requirements, firmware, camera geometry, timing or recovery behaviour changes. Do not infer user approval of a new operating policy from a proposed plan or a passing CI run.
