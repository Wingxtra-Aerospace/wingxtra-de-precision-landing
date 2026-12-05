"""Simulated camera regressions: a two-layout target rendered like a real sensor, from 0.3 m to 12 m."""

import cv2
import numpy as np
import pytest
from pymavlink.dialects.v20 import common as mavlink

from wingxtra_pl.landing_target_layout import parse_layouts
from wingxtra_pl.mavlink_out.udp import LandingTargetEncoder
from wingxtra_pl.transforms import camera_to_body_ned_default
from wingxtra_pl.vision_multitag import DetectorConfig, MultiTagPoseEstimator

W, H = 1280, 960
K = np.array([[1000.0, 0, W / 2], [0, 1000.0, H / 2], [0, 0, 1]])
DICTIONARY = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11)


def square(mid, x, y, side):
    h = side / 2
    return {
        "family": "tag36h11",
        "id": mid,
        "object_points": [
            [x - h, y + h, 0],
            [x + h, y + h, 0],
            [x + h, y - h, 0],
            [x - h, y - h, 0],
        ],
    }


# A4 sheet for the last metres, centred in a ground pad of large tags for altitude.
SHEET = {
    "target_num": 1,
    "markers": [
        square(150, -0.06, 0, 0.12),
        square(151, 0.06, 0.06, 0.04),
        square(152, 0.06, -0.06, 0.04),
    ],
}
PAD = {
    "target_num": 2,
    "markers": [
        square(200, -0.6, 0.6, 0.7),
        square(201, 0.6, 0.6, 0.7),
        square(202, 0.6, -0.6, 0.7),
        square(203, -0.6, -0.6, 0.7),
    ],
}
LAYOUTS = parse_layouts({"layouts": [SHEET, PAD]})


def tag_image(mid, px=200):
    make = getattr(cv2.aruco, "generateImageMarker", None) or cv2.aruco.drawMarker
    # Keep the white quiet zone a printed tag has around its border.
    return cv2.copyMakeBorder(
        make(DICTIONARY, mid, px),
        px // 8,
        px // 8,
        px // 8,
        px // 8,
        cv2.BORDER_CONSTANT,
        value=255,
    )


def camera_frame(rvec, tvec, seed=0, up=2):
    """Supersample, then blur, add sensor noise and quantise, so corners are not pixel-perfect."""
    big = np.full((H * up, W * up), 90, np.float32)
    scale = np.diag([up, up, 1.0])
    R = cv2.Rodrigues(np.asarray(rvec, float))[0]
    t = np.asarray(tvec, float)
    homography = scale @ K @ np.column_stack([R[:, 0], R[:, 1], t])
    for layout in LAYOUTS:
        for m in layout.markers.values():
            # The printed paper extends one border width beyond the tag.
            c = m.corners_xyz[:, :2]
            centre, half = c.mean(0), (c.max(0) - c.min(0)) / 2 * 1.25
            paper = np.array([[-1, 1], [1, 1], [1, -1], [-1, -1]]) * half + centre
            img = tag_image(m.marker_id)
            n = img.shape[0] - 1
            src = np.float32([[0, 0], [n, 0], [n, n], [0, n]])
            dst = (
                cv2.perspectiveTransform(paper.reshape(-1, 1, 2), homography)
                .reshape(4, 2)
                .astype(np.float32)
            )
            warp = cv2.getPerspectiveTransform(src, dst)
            tag = cv2.warpPerspective(
                img.astype(np.float32),
                warp,
                big.shape[::-1],
                flags=cv2.INTER_LINEAR,
                borderValue=-1,
            )
            big = np.where(tag >= 0, tag, big)
    rng = np.random.default_rng(seed)
    img = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA)
    img = cv2.GaussianBlur(img, (0, 0), 0.7) + rng.normal(0, 3, img.shape)
    return np.clip(img, 0, 255).astype(np.uint8)


def looking_down(tilt_deg=0.0, yaw_deg=20.0):
    down = np.diag([1.0, -1.0, -1.0])
    tilt = cv2.Rodrigues(np.deg2rad([tilt_deg, tilt_deg / 2, yaw_deg]))[0]
    return cv2.Rodrigues(down @ tilt)[0].reshape(3)


def estimate(rvec, tvec, seed=0):
    est = MultiTagPoseEstimator(DetectorConfig(), LAYOUTS, K, np.zeros(5))
    return est.estimate(camera_frame(rvec, tvec, seed))


@pytest.mark.parametrize(
    "height, target_num",
    [
        (0.3, 1),
        (0.6, 1),
        (1.0, 1),
        (1.5, 1),
        (2.5, None),
        (4.0, 2),
        (5.0, 2),
        (6.0, 2),
        (8.0, 2),
        (9.0, 2),
        (12.0, 2),
    ],
)
@pytest.mark.parametrize("tilt, offset", [(0, (0.0, 0.0)), (8, (0.2, 0.12))])
def test_board_origin_accuracy_across_heights(height, target_num, tilt, offset):
    tvec = np.array([offset[0] * height, offset[1] * height, height])
    pose = estimate(looking_down(tilt), tvec, seed=int(height * 10) + tilt)
    assert pose is not None, "no pose"
    # At 2.5 m the sheet is still well resolved, so either layout is a valid choice.
    assert target_num is None or pose["target_num"] == target_num
    error = pose["tvec"] - tvec
    assert np.hypot(*error[:2]) <= 0.01 * height + 0.005
    assert abs(error[2]) <= 0.02 * height + 0.005
    assert pose["reproj_rmse_px"] < 1.5


@pytest.mark.parametrize("height", [0.3, 1.0])
def test_sheet_is_chosen_when_it_is_in_the_middle_of_the_image(height):
    pose = estimate(looking_down(3), [0.01, -0.01, height])
    assert pose["target_num"] == 1
    assert set(pose["used_ids"]) <= set(LAYOUTS[0].markers)


def test_pad_is_chosen_when_the_aircraft_is_over_one_of_its_tags():
    pose = estimate(looking_down(3), [0.6, 0.6, 3.0])
    assert pose["target_num"] == 2


def test_landing_target_angles_match_the_simulated_offset():
    tvec = np.array([0.5, -0.3, 4.0])
    pose = estimate(looking_down(0, yaw_deg=0), tvec)
    body, truth = camera_to_body_ned_default(pose["tvec"]), camera_to_body_ned_default(tvec)
    m = mavlink.MAVLink(None).parse_buffer(
        LandingTargetEncoder().encode(body, 1_000_000, pose["target_num"])
    )[0]
    assert m.angle_x == pytest.approx(np.arctan2(truth[1], truth[2]), abs=0.005)
    assert m.angle_y == pytest.approx(np.arctan2(-truth[0], truth[2]), abs=0.005)
    assert m.distance == pytest.approx(np.linalg.norm(truth), rel=0.02)
    assert m.target_num == 2
