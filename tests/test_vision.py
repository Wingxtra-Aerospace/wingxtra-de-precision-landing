import copy

import numpy as np
import pytest

from wingxtra_pl.landing_target_layout import LandingTargetLayout
from wingxtra_pl.vision_multitag import DetectorConfig, MultiTagPoseEstimator
from conftest import projected_corners, render_board


def estimator(layout, k):
    return MultiTagPoseEstimator(DetectorConfig(), layout, k, np.zeros(5))


def test_real_detector_reads_multiple_tags_and_shared_origin(layout, intrinsics):
    pose = estimator(layout, intrinsics).estimate(render_board(layout, intrinsics))
    assert pose is not None
    assert set(pose["used_ids"]) == set(layout.markers)
    assert np.allclose(pose["tvec"], [0.05, -0.04, 1.4], atol=0.015)
    assert pose["reproj_rmse_px"] < 1


def test_original_ten_tag_layout_actually_detects_multiple_tags(original_layout, intrinsics):
    r, t = [np.pi - 0.08, 0.03, 0.02], [0, 0, 0.9]
    pose = estimator(original_layout, intrinsics).estimate(
        render_board(original_layout, intrinsics, r=r, t=t)
    )
    assert pose is not None
    assert len(pose["used_ids"]) >= 3
    assert np.allclose(pose["tvec"], t, atol=0.02)


def test_single_offset_tag_still_estimates_board_origin(layout, intrinsics):
    corners, ids = projected_corners(layout, intrinsics)
    pose = estimator(layout, intrinsics).estimate_corners(corners[:1], ids[:1])
    assert pose is not None
    assert pose["used_ids"] == [3]
    assert np.allclose(pose["tvec"], [0.05, -0.04, 1.4], atol=1e-5)


def test_whole_corrupt_tag_is_excluded(layout, intrinsics):
    corners, ids = projected_corners(layout, intrinsics)
    corners[-1] = corners[-1] + [70, -40]
    pose = estimator(layout, intrinsics).estimate_corners(corners, ids)
    assert pose is not None
    assert set(pose["used_ids"]) == {3, 12, 41}
    assert np.allclose(pose["tvec"], [0.05, -0.04, 1.4], atol=1e-5)


def test_conflicting_two_tags_do_not_fall_back_to_one(layout, intrinsics):
    corners, ids = projected_corners(layout, intrinsics)
    corners[1] = corners[1] + [100, 80]
    assert estimator(layout, intrinsics).estimate_corners(corners[:2], ids[:2]) is None


def test_unknown_tiny_and_duplicate_tags_are_ignored(layout, intrinsics):
    e = estimator(layout, intrinsics)
    corners, ids = projected_corners(layout, intrinsics)
    assert e.estimate_corners(corners[:1], np.array([[500]])) is None
    assert e.estimate_corners([corners[0] / 100], ids[:1]) is None
    assert e.estimate_corners(corners[:2], np.array([[3], [3]])) is None
    assert e.estimate(np.full((720, 1280, 3), 255, np.uint8)) is None


@pytest.mark.parametrize(
    "mutation", ["duplicate", "family", "nan", "units", "crossed", "nonplanar"]
)
def test_invalid_board_rejected(board_data, mutation):
    b = copy.deepcopy(board_data)
    m = b["markers"][0]
    if mutation == "duplicate":
        b["markers"].append(copy.deepcopy(m))
    if mutation == "family":
        m["family"] = "tag16h5"
    if mutation == "nan":
        m["object_points"][0][0] = float("nan")
    if mutation == "units":
        m["object_points"] = (np.array(m["object_points"]) * 1000).tolist()
    if mutation == "crossed":
        m["object_points"][1], m["object_points"][2] = m["object_points"][2], m["object_points"][1]
    if mutation == "nonplanar":
        m["object_points"][0][2] = 0.1
    with pytest.raises(ValueError):
        LandingTargetLayout.from_dict(b)


def square(mid, x, y, side):
    h = side / 2
    points = [[x - h, y + h, 0], [x + h, y + h, 0], [x + h, y - h, 0], [x - h, y - h, 0]]
    return {"family": "tag36h11", "id": mid, "object_points": points}


@pytest.mark.parametrize("height", [0.6, 1.0, 1.5])
def test_tilted_multi_size_board_keeps_every_consistent_tag(intrinsics, height):
    # One large and three small tags on one sheet, seen from a tilted, offset camera.
    layout = LandingTargetLayout.from_dict(
        {
            "markers": [
                square(150, -0.13, 0, 0.17),
                square(151, 0, 0, 0.042),
                square(152, 0, -0.08, 0.042),
                square(153, 0, 0.08, 0.042),
            ]
        }
    )
    r, t = [np.pi - 0.14, 0.07, 0.35], [0.25 * height, 0.15 * height, height]
    pose = estimator(layout, intrinsics).estimate(render_board(layout, intrinsics, r=r, t=t))
    assert pose is not None
    assert set(pose["used_ids"]) == set(layout.markers)
    assert np.allclose(pose["tvec"], t, atol=0.01 * height)


def test_large_tags_decimate_detection_without_losing_accuracy(layout, intrinsics):
    e = estimator(layout, intrinsics)
    image = render_board(layout, intrinsics, t=[0.05, -0.04, 0.45])
    first = e.estimate(image)
    assert e.decimate > 1
    second = e.estimate(image)
    assert second is not None
    assert set(second["used_ids"]) == set(first["used_ids"])
    assert np.allclose(second["tvec"], first["tvec"], atol=0.002)


def test_decimated_frame_that_misses_every_tag_retries_at_full_resolution(layout, intrinsics):
    e = estimator(layout, intrinsics)
    e.decimate = 4
    # At 6 m the tags are too small for a quarter-size image but readable at full size.
    pose = e.estimate(render_board(layout, intrinsics, t=[0.05, -0.04, 6.0]))
    assert pose is not None
    assert e.decimate == 1


def test_several_layouts_need_unique_ids_and_allow_large_ground_tags():
    from wingxtra_pl.landing_target_layout import parse_layouts

    sheet = {"markers": [square(150, 0, 0, 0.17)]}
    pad = {"target_num": 2, "markers": [square(160, 0, 0, 6.1)]}
    layouts = parse_layouts({"layouts": [sheet, pad]})
    assert [layout.target_num for layout in layouts] == [0, 2]
    with pytest.raises(ValueError, match="unique across all layouts"):
        parse_layouts({"layouts": [sheet, {"markers": [square(150, 1, 1, 0.1)]}]})


def test_layout_nearest_the_image_centre_is_solved_and_reported(intrinsics):
    from wingxtra_pl.landing_target_layout import parse_layouts

    near = {"target_num": 1, "markers": [square(150, 0, 0, 0.2), square(151, 0.25, 0, 0.1)]}
    far = {"target_num": 2, "markers": [square(160, 0.6, 0.3, 0.2)]}
    layouts = parse_layouts({"layouts": [near, far]})
    r, t = [np.pi - 0.05, 0.03, 0.2], [0, 0, 1.5]
    corners, ids = [], []
    for layout in layouts:
        c, i = projected_corners(layout, intrinsics, r=r, t=t)
        corners += c
        ids += i.flatten().tolist()
    pose = MultiTagPoseEstimator(
        DetectorConfig(), layouts, intrinsics, np.zeros(5)
    ).estimate_corners(corners, np.array(ids).reshape(-1, 1))
    assert pose["target_num"] == 1
    assert set(pose["used_ids"]) == {150, 151}
    assert np.allclose(pose["tvec"], t, atol=1e-5)
