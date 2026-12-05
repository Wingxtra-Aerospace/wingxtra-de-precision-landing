# Progress history

Append dated entries; retain earlier results and decisions. Current task states live only in [PROJECT_STATUS.md](PROJECT_STATUS.md).

## 2026-09-14 — P01/P02: establish the programme baseline

- User requested the full fixed-camera/gimbal/QuadPlane plan and continuing progress updates. Implementation of the new functionality remains on hold pending a later instruction.
- Verified main `e07fd2fefbc450313972bae3f133cf315afc0870` includes merged PR #34. Its tree is identical to `9402aab7f5e3448fe99bcb867a7588412521bb46`; [workflow 34795056753](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/actions/runs/34795056753) reports success for that implementation. A separate successful workflow on the merge commit itself is not claimed.
- Recorded completed software deliverables separately from unperformed hardware, SITL and aircraft validation. Preserved the earlier milestone/runbook files as historical references.
- Added task IDs, milestone dependencies, acceptance criteria, unresolved inputs, a validation matrix, decision history, contributor instructions and a PR update checklist.
- Recorded the selected CM4/Pixhawk hardware, the pending Landmark reference and the reviewed gimbal/QuadPlane limitations. No camera, firmware, numeric operating envelope or failure policy was invented.
- Published the plan as [PR #35](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/pull/35), initially at `88cb5114ec89ba7e8ebc3147fc68ba7a5ae5bee8`. The remote Git tree exactly matches the locally checked tree. P01 remains in review until merge.

## 2026-09-14 — P02: establish PR event reconciliation

- Created and enabled **Update Wingxtra project progress** for this repository. Supported PR lifecycle, commit, human-review and new-comment events trigger evidence reconciliation after the initial plan is merged.
- The watcher may propose documentation-only updates through a progress PR. It must not implement deferred features, alter aircraft configuration, deploy, contact other people or merge automatically. It skips unchanged facts and its own bookkeeping loops.
- Documented coverage limits: direct pushes without PRs, standalone CI completion, edited/deleted comments and offline tests do not directly trigger it. No live event execution is claimed yet. Contributor instructions cover updates during our active work.
- Checked Markdown links/anchors, task/test ID uniqueness, code-fence balance and whitespace. The change contains only planning/contributor documents and README/archive pointers; runtime code, applets, tests, dependency files, packaging and workflows are unchanged.
- Next: merge the planning PR, verify the first relevant reconciliation, then resolve the recorded hardware/firmware and operating-policy inputs. Feature implementation remains deferred.

## 2026-09-14 — P01/P02/F01–F04/G01–G05: authorise and start implementation

- User explicitly authorised selectable fixed/gimbal camera support and a Wingxtra QuadPlane applet, superseding the planning-only implementation hold (D09).
- PR #35 merged as `5194f27551b4fad534915fbdd21e4d16febb77ff`; the planning baseline is now on main. Its head `6f7a002ea72880a609774b31193d333435c8f430` passed [workflow 34821277783](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/actions/runs/34821277783). This is software evidence, not SITL, bench or flight evidence.
- The first live merge reconciliation was observed. P01 and P02 meet their scoped planning/tracking acceptance; ongoing evidence maintenance remains L04.
- Started a reviewable implementation with editable camera connection presets, explicit fixed/gimbal modes, fail-closed gimbal attitude transformation, bounded receive-time matching, diagnostics and per-stream calibration identity.
- Added a Wingxtra applet derived from upstream `plane_precland.lua` at `9456449a442617b2af1c3132b64c3120f1694583`, retaining GPL provenance. The applet keeps fixed mode independent of mount APIs and supports measured, optional opt-in gimbal pointing.
- Corrected F05 so fixed-camera milestone M2 no longer depends on gimbal test T08 or release test T14, resolving the review finding on PR #35.
- Remaining: code review/CI, version-matched Lua/SITL, actual camera/gimbal identity, latency and lever-arm measurements, CM4/Pixhawk bench tests, approved recovery policy and controlled flight evidence.

## 2026-09-14 — G03: remove unused test variable

- In [PR #36](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/pull/36), manually removed only the unused `half = math.sqrt(0.5)` assignment from `test_earth_frame_status_uses_delta_yaw_to_recover_vehicle_frame`; retained the assignment used by the downward-camera test. Change starts from `34516b866b4ea80c5733682efc5d7b17ab9e3f48`.
- Local validation: `ruff check --select F841 src tests` passed; `python -m pytest -q tests/test_gimbal_modes.py::test_earth_frame_status_uses_delta_yaw_to_recover_vehicle_frame` reported **1 passed**. `ruff check src tests` still reports the separate unused NumPy import (F401) in the same file.
- G03 remains IN REVIEW. This fixes one lint blocker without changing test assertions or runtime behaviour; full CI, applet review, SITL, bench and flight acceptance remain outstanding.

## 2026-09-14 — F02/G03/G04: clear lint and applet validation blockers

- Removed the unused `import numpy as np` from `tests/test_gimbal_modes.py` in [PR #36](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/pull/36), starting from `e8b19575bcf404a59765b447f78ad2d0dc369ad2`. The earlier `half` fix is retained.
- Applied the existing Ruff and Prettier formatters to the six files rejected by formatting checks, without changing their behaviour.
- Corrected `mount:get_attitude_euler` unpacking using the [pinned upstream Lua API declaration](https://github.com/ArduPilot/ardupilot/blob/9456449a442617b2af1c3132b64c3120f1694583/libraries/AP_Scripting/docs/docs.lua): it returns roll, pitch and yaw without a success flag. The prior code could mistake yaw for pitch. Added an executable Lua API-stub harness and a CI step for it.
- Local validation: `ruff check src tests`, `ruff format --check src tests`, `node --check src/wingxtra_pl/static/app.js` and `npm run format:check` passed. `python -m pytest -q` reported **78 passed** with two dependency deprecation warnings. The existing browser smoke test passed. `luatex --luaonly tests/test_quadplane_applet.lua` ran Lua 5.3 and reported **12 scenarios passed**; the same harness failed against parent `e8b19575bcf404a59765b447f78ad2d0dc369ad2` on the downward-pitch case, confirming it detects the return-order defect.
- F02/G03/G04 remain IN REVIEW. Full CI/container results and independent applet review remain pending; Lua API stubs do not establish firmware/SITL, bench or flight acceptance.

## 2026-09-14 — F02/G01–G05/T06–T07: passing CI with outstanding gimbal defects

- Reconciled [PR #36](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/pull/36) at `fa363e5680e577784194b3f023f114eecf16e055` against main `5194f27551b4fad534915fbdd21e4d16febb77ff`. The implementation is open/in review, not merged or accepted. Its earlier tracker changes already record the user-authorised scope (D09), PR #35's merge and the fixed-camera F05/M2 dependency correction; those facts are retained consistently here.
- The unused `half` fix (`e8b19575bcf404a59765b447f78ad2d0dc369ad2`), NumPy-import/format fixes and corrected Lua attitude-return handling (`fa363e5680e577784194b3f023f114eecf16e055`) are present. [CI run 34827077062](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/actions/runs/34827077062) reports success, last updated 09:20:17 UTC: 78 Python tests, 12 Lua API-stub scenarios, lint/format, browser checks and native AMD64/ARM64 container validation. Exact jobs and artifact IDs are recorded in [earlier review evidence](PROJECT_STATUS.md#earlier-implementation-review--pr-36). The manifest/push stages are intentionally skipped for PRs.
- Independently verified the automated [frame-conversion finding](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/pull/36#discussion_r4003725723) and [device-time finding](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/pull/36#discussion_r4003725728) against this current tree. A read-only synthetic 10° rolled-aircraft case returns a vertical BODY_FRD target instead of the required lateral component; repeated device time with fresh receive timestamps is still accepted. The diagnostic inputs/results are recorded in PROJECT_STATUS; they are software observations, not physical measurements or chosen acceptance thresholds.
- G01–G03/G05 remain IN REVIEW with T06/T07 acceptance blocked. Clarified those matrix cases to include full aircraft-attitude composition and nonadvancing device time, reordered data and reboot/wrap policy. No gimbal task had been accepted, so no DONE task is reopened; passing CI remains valid only for the cases it exercised.
- D09 supersedes the earlier planning hold, as already proposed in PR #36; no aircraft policy, model, firmware or operating limit is newly selected. No human review/approval, SITL, bench, flight or supplied Landmark evidence was available.
- This documentation-only reconciliation records newly verified defects and completed CI evidence that PR #36's tracker did not yet contain. Next: fix the two gimbal defects with targeted regressions, retain fixed-camera coverage, then perform the remaining firmware/integration acceptance. No runtime, tests, workflows, applets or aircraft settings were modified by this reconciliation.

## 2026-09-14 — G01–G03/G05/T06–T07: correct aircraft geometry and stale device clocks

- User authorised the two remaining gimbal fixes. [PR #36](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/pull/36), commit [`176c9e0c3b761a158b88058049c0176d6bb68fe1`](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/commit/176c9e0c3b761a158b88058049c0176d6bb68fe1), adds the correction starting from `fa363e5680e577784194b3f023f114eecf16e055`: selected-autopilot ATTITUDE/ATTITUDE_QUATERNION ingestion and full horizon/heading-to-BODY_FRD composition. Kept fixed mode independent and retained the configured body-down envelope.
- Added per-source clock progression, startup priming, duplicate/reorder rejection, bounded uint32 wrap and no automatic rollback/reboot rebasing. Aircraft/gimbal/frame age and pair skew are gated; invalid feedback clears healthy history and ambiguous device selection is rejected. D10 records these implementation choices without claiming physical clock synchronisation or choosing an aircraft loss policy.
- Local validation: **126 Python tests pass**, including **56 camera/gimbal tests**, with two dependency deprecation warnings; Ruff lint and formatting pass for all 32 Python files. Four new wire/service regression cases executed against the earlier source fail on the original incorrect-vector and stale-acceptance assertions; all pass on the correction. These are automated software tests, not SITL or hardware evidence.
- Preserved the earlier PR #37 review findings and CI evidence as historical records. Updated work states/next actions and T06/T07 software evidence; G01–G03/G05 remain IN REVIEW. Bench/HIL, exact camera/gimbal/firmware, exposure timing, lever arms, aircraft recovery policy and flight qualification remain open.
- [CI run 34830596708](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/actions/runs/34830596708), attempt 1, completed successfully at the recorded head; last updated 2026-09-14 10:00:33 UTC. The Python job and both native container test runs each report **126 passed**. All **12 Lua API-stub scenarios**, lint/format, browser and container startup/health checks pass. Exact job IDs, artifact IDs and archive digests are recorded in [current correction evidence](PROJECT_STATUS.md#merged-cameragimbal-implementation). Registry/manifest publication is intentionally skipped for PRs.
- At that snapshot the implementation remained open and unmerged, with no human review submission or supplied SITL, hardware, flight or Landmark evidence. The later merge is recorded in the following entry.


## 2026-09-14 — F01–F04/G01–G05: merge selectable camera modes and applet

- [PR #36](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/pull/36) merged on 2026-09-14 as [`4819cebf823f573c738f343304556fa85ffdb88d`](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/commit/4819cebf823f573c738f343304556fa85ffdb88d). Its tree `42cc5f3d12889773577922c3776c0217cd04cfc6` exactly matches tested source head `176c9e0c3b761a158b88058049c0176d6bb68fe1`. The PR records one automated COMMENTED review and no human review submission; the human merge is recorded separately from code-review evidence.
- [Post-merge workflow 34841164832](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/actions/runs/34841164832) completed successfully at 12:05:53 UTC. Python job `103966236658`, AMD64 job `103966538527`, ARM64 job `103966538606` and manifest job `103967428823` pass. The Python and both native container runs report **126 tests passed**; **12 Lua API-stub scenarios**, browser, formatting and container startup/health checks pass.
- The workflow published immutable AMD64 digest `sha256:b15e1f19d3a2233e6ad77cc2e433c035863e97d5231551d8009c2d3d558e3043`, ARM64 digest `sha256:c3c01bc9c9f39b547f162af30f85ee81cd36f45f53870e647777684c4843792e` and combined manifest `sha256:f1c4de51d21dc098b99d9b00298835ee90d7f969fd2d90bffdeef8c56449a90d` under commit-qualified GHCR tags. Artifacts: Python `10345699451`, AMD64 `10345879304`, ARM64 `10345993646`.
- F01 and F04 now meet their scoped merged-software acceptance. F02–F03 and G01–G05 remain IN PROGRESS because version-matched SITL, measured timing/geometry, selected hardware, control/loss policy and integrated acceptance are outstanding. No CM4 installation, physical-camera/gimbal test, aircraft-setting change, flight qualification or Landmark comparison is inferred.
- PR #37 was reconciled onto current main as a five-document tracking update. Next: complete R01–R04 inputs, version-matched SITL and the CM4/Pixhawk/camera/gimbal bench matrix before controlled flight work.

## 2026-09-14 — F01–F04/G01–G05/L04: review the resolved merges

- The user requested a merge-integrity and readiness review. Main `d6ed94a5474ba869b15299b1d4cfa310c816cc84` retains PR #36's tested source `176c9e0c3b761a158b88058049c0176d6bb68fe1`; only the five tracking documents differ. Its tree `23e7fe8f4f42aab858d56133adc263b39d32faaa` exactly matches final PR #37 head `0be3fd0ed15adbe9aa94f95b011c330f5b78aab4`. No conflict markers, whitespace errors or lost source/test/applet changes were found.
- [Workflow 34846268164](https://github.com/Wingxtra-Aerospace/wingxtra-de-precision-landing/actions/runs/34846268164) passes on that exact main commit: Python job `103982856299` executes 126 Python tests and 12 Lua API-stub scenarios, plus lint/format and browser checks. AMD64 `103983220517` and ARM64 `103983220530` reuse cached test-build layers and freshly pass startup/health/metadata/disabled-output checks. Earlier native runs under workflow 34841164832 each executed 126 tests; this distinction is retained in PROJECT_STATUS.
- Manifest job `103983887907` publishes the commit-qualified candidate with combined digest `sha256:95d5316e4f9752a960cb575dbd49dbe536d70ce2c0cb0caf784f6d3af01b22e7`. Exact run/artifact links are in the [merge review](PROJECT_STATUS.md#merge-integrity-review--2026-09-14). No physical installation is inferred.
- Rechecked the current checkout locally: 126 Python tests pass with two dependency deprecation warnings; Ruff lint/format, JavaScript syntax and 12 Lua API-stub scenarios pass. Reviewed current camera profiles, frame/clock handling, applet gates and packaging. No new merge-related runtime defect was identified; firmware-mode/recovery, measured timing/offset and hardware acceptance remain outstanding.
- Corrected tracker wording that implied qualification had started; tied the older archive-digest table explicitly to PR-head run 34830596708 and changed historical implementation wording to past tense. Pinned the initial source-review links to their actual baseline, aligned O01/O09 dependencies with F01's completed vendoring scope, and made the next actions follow D03's fixed-camera-first sequence. No architectural decision, task acceptance, flight setting or runtime behaviour changed.
- This documentation-only correction updates current status and evidence; F02–F03/G01–G05 remain IN PROGRESS. Next: R01–R04 inputs, version-matched fixed-camera SITL, measured CM4/Pixhawk commissioning, then the gated fixed/gimbal qualification sequence. Landmark comparison remains blocked on supplied material.

## 2026-12-03 — L05: version-tagged image for the FlightOS extension store

- The user decided (D11) to list this extension in the FlightOS-Extensions store from a public GHCR package. The FlightOS extension manager lists only semver-tagged versions; commit-only tags appear as unstable builds with no store metadata or compatibility.
- The manifest job now adds `<version>` (the `v*` git tag without its `v`) to the combined image when the workflow runs for a tag. Branch and PR behaviour is unchanged.
- Validation: workflow diff reviewed; the tag path is exercised only when `v1.0.0-rc.2` is pushed after merge. No runtime, flight setting or test behaviour changed.
- Next: merge, push `v1.0.0-rc.2`, confirm the `1.0.0-rc.2` tag and digest in GHCR, then reference it from the FlightOS-Extensions manifest. Installation through the store is not commissioning (F05) or flight qualification.

## 2026-12-05 — L05: tag builds check the image version labels

- L05 publishing worked for `1.0.0-rc.2`: tag run 47048780835 published `1.0.0-rc.2` (`sha256:eeb0c565…7da07`) and FlightOS-Extensions `22368a8` lists it.
- The `version` and `org.opencontainers.image.version` labels are written by hand in the Dockerfile, while the store version comes from the git tag. A tag pushed without updating them would be listed as the new version but report the old one on vehicles. Tag builds now run `tools/check_version_labels.sh` after building each architecture and fail before anything is pushed when either label differs from the tag without its `v`.
- Validation: the script passed against the published `1.0.0-rc.2` image with `1.0.0-rc.2` and failed (exit 1, both labels reported) with `1.0.0`. The workflow step runs only for tag builds, so this PR's CI does not exercise it; the next `v*` tag does. No runtime, flight setting or test behaviour changed.
- Next: merge. Before the next release tag, update both Dockerfile labels (and `pyproject.toml`) to the new version.

## 2026-12-05 — REF01/D12: tilted multi-tag boards no longer lose the target

- REF01 moved from BLOCKED to IN PROGRESS: the user supplied the Landmark card and authorised reverse engineering. It was reviewed read-only outside the repository; nothing from it is stored here.
- A rendering simulation of a one-sheet multi-size board (one large and three small tags) with the Landmark camera's intrinsics found that, whenever two or more tags were visible and the camera was tilted 8°, the estimator returned no target from 0.25 m to 2 m. Cause: the corner-level `solvePnPRansac` outlier step. OpenCV's RANSAC always fits its samples with EPnP, which is unreliable on a planar board, so it marked consistent tags as outliers and the two-tag rule then rejected the frame. The final all-tag IPPE solve fitted the same frames to about 0.25 px.
- D12: the estimator now runs one IPPE solve over all tags and drops whole tags, worst first, only when that solve fails the existing reprojection gates. Contradictory two-tag evidence is still rejected.
- Validation: the new `test_tilted_multi_size_board_keeps_every_consistent_tag` fails on the previous code at 0.6, 1.0 and 1.5 m and passes now; all vision tests pass. In the simulation every case from 0.25 m to 6 m now gives a pose (0–11 cm lateral error); the A4 board is out of range from about 8 m. The Linux-only socket tests were not run locally; CI runs them.
- Limitations: simulation and unit tests only. No camera, bench or flight evidence; F05 and V01–V03 are unchanged.
- Next: camera sources for the Pi camera, USB and Ethernet gimbal cameras; TIMESYNC timestamps and a board-derived DISTANCE_SENSOR; then a recorded comparison against the Landmark system over the same board.

## 2026-12-05 — D13/F05: one container for Ethernet, USB and Pi cameras

- D13: the user wants Ethernet gimbal, USB and Raspberry Pi CSI cameras all supported. The code already had `rtsp`, `mjpeg`, `v4l2` and `picamera2` sources, but the container could open neither local kind: it had no camera device access and no Picamera2.
- The arm64 image now installs `python3-picamera2` from the Raspberry Pi archive (key pinned by SHA-256). The extension binds `/dev` and `/run/udev` (read-only) and may use only character devices with majors 81 (video4linux), 237 (media) and 252 (DMA-heap), read from the FlightOS test Pi's kernel. Capabilities stay dropped.
- Frames now carry their capture time where the driver provides it: Picamera2's `SensorTimestamp` (CLOCK_BOOTTIME) and V4L2's buffer timestamp (CLOCK_MONOTONIC). Stamps that are missing, in the future or more than 1 s old fall back to receipt time. Picamera2 auto-exposure prefers short exposures, as the reference system does.
- Validation: on the test Pi (Raspberry Pi 4, Logitech C310), OpenCV's V4L2 buffer timestamps were on the same clock as `time.monotonic()`, and frames were already 70–107 ms old when returned. Previously that age was ignored. New `tests/test_camera.py` covers the timestamp mapping; vision and import tests pass. This PR's CI builds and tests the arm64 image with Picamera2.
- Limitations: no CSI camera has been tested; the extension has not yet been run on the Pi with the new device rules. F05 commissioning and V01–V03 are unchanged.
- Next: run the PR image on the test Pi with the C310, then a CSI camera; adaptive decimation; multiple layouts; TIMESYNC and DISTANCE_SENSOR.

## 2026-12-05 — D13 bench check, D14: adaptive detection scale

- D13 (PR #43) merged. Its `main` image ran on the test Pi with exactly its label permissions (capabilities dropped; video, media and DMA-heap devices only) and opened the Logitech C310 through `v4l2`: 640×480 frames, preview served, measurements logged with capture-time ages of 73–85 ms, and the expected "Calibrate this camera" state. The C310 ran at about 7 fps in room light (long auto-exposure). No CSI camera was available.
- D14: detection now downscales 2× or 4× while the largest visible tag keeps at least 5 px per tag cell and refines corners at full resolution; a downscaled frame with no detection is retried at full resolution in the same frame.
- Validation (A4 one-sheet multi-size board rendered with the reference camera's intrinsics, 1280×960, desktop CPU): detection time fell from about 9–11 ms to 1.4–2.2 ms between 0.3 m and 2 m. Lateral error stayed under 0.2 cm and height error within 1.4 cm there. From 3 m up it stays at full resolution with unchanged results. Following the smallest tag instead only downscaled at 0.3 m. New tests cover engagement with unchanged pose, and the same-frame fallback (fails if the fallback is removed).
- Limitations: timings are desktop simulation; Pi CPU timing and real-camera behaviour are not yet measured. F05 and V01–V03 unchanged.
- Next: multiple layouts and Landmark file imports; TIMESYNC and DISTANCE_SENSOR.

## 2026-12-05 — D15/REF01: several layouts and Landmark file imports

- D14 (PR #44) merged.
- D15: the board file may hold several layouts; IDs must be unique across them. Each frame solves the layout whose detected tag is nearest the image centre and sends its `target_num`. Tag size and coordinate limits rose to 10 m and 20 m so ground-scale patterns load. Selecting several files in the board import combines them.
- Landmark `camera_calibration.json` files import directly, rescaled from their calibrated size to the configured resolution; a different aspect ratio (a cropped mode) is refused. Imported calibrations have no per-view errors and are marked `imported_from`.
- Validation: both reference layouts (an A4 sheet and a ground spiral up to 6.1 m tags) load together; the reference calibration imports at 1640×1232 and 820×616 and is refused at 1280×720. New tests cover layout limits and unique IDs, nearest-layout selection with `target_num`, calibration rescaling and the cropped-mode refusal, all on synthetic data; vision, calibration and camera tests pass locally. A test of an exactly straight-down view with noise-free corners exposed a numerical singularity in the planar solver; it disappears with 10⁻⁶ rad of tilt or 0.2 px of corner noise, so it cannot occur with real images and the test uses a realistic tilt.
- Limitations: no reference files are stored in the repository; no camera or flight evidence. F05 and V01–V03 unchanged.
- Next: TIMESYNC timestamps and a board-derived DISTANCE_SENSOR.

## 2026-12-05 — D16: PLND_LAG suggestion and board-derived DISTANCE_SENSOR

- Checked ArduPilot master: `handle_landing_target` passes `time_usec` only to the jitter correction, and AC_PrecLand uses `PLND_LAG` for delay. TIMESYNC was therefore not implemented; the status now suggests a `PLND_LAG` from measured capture-to-send delay.
- Added optional `output.distance_sensor` (default off, fixed camera): `DISTANCE_SENSOR` with orientation PITCH_270 from the ray–plane range to the board, sent on the same transport after each LANDING_TARGET.
- Validation: unit tests for the packet fields, the level/tilted/steep board range and gimbal-mode exclusion; ruff clean. Full suite on Windows shows only the known Linux-only socket failures. No SITL, bench rangefinder or flight evidence yet.
- Next: set `PLND_LAG` from the suggestion on the bench; SITL check of `RNGFND1_TYPE=10` with the board range.

## 2026-12-05 — D17/T02: simulated-camera regressions, layout choice, corner refinement and OpenCV

- Added `tests/test_simulation.py`: an A4 multi-size sheet centred in a four-tag 0.7 m ground pad, rendered supersampled with blur and sensor noise at 1280×960, from 0.3 to 12 m, level and 8° tilted with offset. Checks lateral error ≤ 1 % of height + 5 mm, height error ≤ 2 % + 5 mm, reprojection RMS, the chosen layout and the encoded LANDING_TARGET angles and distance.
- Defect 1: between 4 and 8 m the nearest-centre layout rule solved the small sheet tag instead of the ground pad (14 cm height error at 6 m). Layout choice now only considers well-resolved tags; about 2 mm at 6 m.
- Defect 2 (found when CI ran the suite inside the container): Debian's OpenCV 4.6 failed 12 of 26 cases. It detected the 70 cm tags' outlines but rejected them at full resolution (no pad tag at 4 m, nothing at 0.3 m), and its fixed 5 px refinement window moved small-tag corners up to 2 px. Refinement is now done by the service with a window sized to the tag cells.
- Defect 3: the container and native installer switch to pip OpenCV 4.10.0.84, the newest wheel that runs on Debian's NumPy 1.24 needed by Picamera2.
- Validation: CI builds both container images with pip OpenCV 4.10 and runs the full suite inside them; amd64 and arm64 pass at commit 95de166. Earlier, on the test Pi's arm64 image, pip OpenCV 4.10 imported alongside Debian NumPy 1.24 and Picamera2; locally (OpenCV 4.13) 45 vision and simulation tests pass; 3 simulation tests fail without the layout fix. Simulation only; no camera or flight evidence for the change.

## 2026-12-05 — Release 1.0.0-rc.3

- Bumped package, image labels and docs to 1.0.0-rc.3 and wrote its changelog entry (D12–D17 and the fixed/gimbal work since rc.2). D17 marked merged.
- After #48 merged, the arm64 image from main captured 1280×720 frames from the bench C310 over V4L2 with OpenCV 4.10 inside the extension's container restrictions. Detection ran slowly on that Pi (CPU held at 600 MHz by under-voltage); OpenCV 4.10 measured about 45 % slower than 4.6 on the same frame there.
- Remains a release candidate: no SITL, bench-landing or flight qualification.

## Entry template

Copy for the next meaningful change:

```text
Date / task IDs / short description:
Previous state -> new state:
What changed and why:
Commit / PR / artifact references:
Validation performed and exact result:
Limitations / evidence invalidated:
Decisions resolved or superseded:
Blockers and next action:
```

Do not mark a task done merely because its PR opened, tests were proposed or a different system landed successfully. Automated reconciliation should avoid entries for events that do not change a tracked fact.
