"""Joint board pose from all visible known tags, with whole-tag outlier rejection."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

from .landing_target_layout import LandingTargetLayout


@dataclass
class DetectorConfig:
    opencv_dictionary: str = "DICT_APRILTAG_36h11"
    min_tag_edge_px: float = 12
    max_reprojection_px: float = 3
    # Downscale before detection while the largest visible tag keeps this many pixels per cell.
    min_px_per_cell: float = 5
    max_decimate: int = 4


# A tag36h11 marker spans 8 cells: 6 data cells plus the black border.
TAG_CELLS = 8


def _min_edge(points):
    return float(np.min(np.linalg.norm(points - np.roll(points, -1, axis=0), axis=1)))


class MultiTagPoseEstimator:
    def __init__(
        self,
        cfg: DetectorConfig,
        layouts: LandingTargetLayout | list[LandingTargetLayout],
        camera_matrix: np.ndarray,
        dist_coeffs: np.ndarray,
    ):
        if cfg.opencv_dictionary != "DICT_APRILTAG_36h11":
            raise ValueError("This board format requires DICT_APRILTAG_36h11")
        self.cfg = cfg
        self.layouts = [layouts] if isinstance(layouts, LandingTargetLayout) else list(layouts)
        self.layout_of = {mid: layout for layout in self.layouts for mid in layout.markers}
        self.K = np.asarray(camera_matrix, dtype=np.float64)
        self.dist = np.asarray(dist_coeffs, dtype=np.float64)
        self.dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11)
        # Both the OpenCV <4.7 and >=4.7 ArUco APIs are supported.
        self.params = (
            cv2.aruco.DetectorParameters()
            if hasattr(cv2.aruco, "ArucoDetector")
            else cv2.aruco.DetectorParameters_create()
        )
        # Corners are refined here instead: OpenCV 4.6 uses a fixed 5 px window, which drags the
        # corners of small tags towards their inner cells.
        self.params.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_NONE
        self.detector = (
            cv2.aruco.ArucoDetector(self.dictionary, self.params)
            if hasattr(cv2.aruco, "ArucoDetector")
            else None
        )
        self.decimate = 1

    def _detect_markers(self, gray):
        if self.detector is not None:
            corners, ids, _ = self.detector.detectMarkers(gray)
        else:
            corners, ids, _ = cv2.aruco.detectMarkers(gray, self.dictionary, parameters=self.params)
        return corners, ids

    def _detect_at(self, gray, d):
        small = (
            gray
            if d == 1
            else cv2.resize(gray, None, fx=1 / d, fy=1 / d, interpolation=cv2.INTER_AREA)
        )
        corners, ids = self._detect_markers(small)
        # Area downscaling maps pixel centres as x_full = (x_small + 0.5) * d - 0.5.
        corners = [self._refine(gray, (np.asarray(c, np.float32) + 0.5) * d - 0.5) for c in corners]
        return list(corners), [] if ids is None else [int(i) for i in np.asarray(ids).flatten()]

    def detect(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if frame.ndim == 3 else frame
        corners, ids = self._detect_at(gray, self.decimate)
        if not ids and self.decimate > 1:
            # The large tag may have left the view; small tags need full resolution.
            corners, ids = self._detect_at(gray, 1)
        self._update_decimate(corners)
        return corners, np.array(ids).reshape(-1, 1) if ids else None

    @staticmethod
    def _refine(gray, corners):
        # A window wider than one cell converges on inner cell corners instead of the tag outline.
        half = int(np.clip(_min_edge(corners.reshape(4, 2)) / TAG_CELLS * 0.4, 1, 5))
        points = corners.reshape(-1, 1, 2).astype(np.float32)
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.01)
        cv2.cornerSubPix(gray, points, (half, half), (-1, -1), criteria)
        # Refinement that wanders off the outline is discarded.
        moved = np.linalg.norm(points.reshape(4, 2) - corners.reshape(4, 2), axis=1).max()
        return (points if moved <= half + 1 else corners.reshape(-1, 1, 2)).reshape(1, 4, 2)

    def _update_decimate(self, corners):
        if not corners:
            self.decimate = 1
            return
        largest_edge = max(
            float(np.min(np.linalg.norm(p - np.roll(p, -1, axis=0), axis=1)))
            for p in (np.asarray(c, np.float64).reshape(4, 2) for c in corners)
        )
        px_per_cell = largest_edge / TAG_CELLS
        d = 1
        while d * 2 <= self.cfg.max_decimate and px_per_cell / (d * 2) >= self.cfg.min_px_per_cell:
            d *= 2
        self.decimate = d

    def estimate(self, frame):
        return self.estimate_corners(*self.detect(frame))

    def _solve(self, selected):
        obj = np.concatenate([s[1] for s in selected]).astype(np.float64)
        img = np.concatenate([s[2] for s in selected]).astype(np.float64)
        try:
            result = cv2.solvePnPGeneric(obj, img, self.K, self.dist, flags=cv2.SOLVEPNP_IPPE)
        except cv2.error:
            return None
        best = None
        # IPPE returns both planar solutions; choose physically visible minimum error.
        for r, t in zip(result[1], result[2]):
            if not np.isfinite(r).all() or not np.isfinite(t).all():
                continue
            rotation = cv2.Rodrigues(r)[0]
            if np.any((obj @ rotation.T + t.reshape(3))[:, 2] <= 0) or t[2, 0] <= 0:
                continue
            projected = cv2.projectPoints(obj, r, t, self.K, self.dist)[0].reshape(-1, 2)
            errors = np.linalg.norm(img - projected, axis=1)
            rms = float(np.sqrt(np.mean(errors**2)))
            if np.isfinite(rms) and (best is None or rms < best[0]):
                best = (rms, r, t, errors)
        return best

    def estimate_corners(self, corners, ids):
        if ids is None:
            return None
        selected = []
        all_ids = [int(i) for i in np.asarray(ids).flatten()]
        # A duplicated ID cannot identify a unique physical board corner.
        for corner, mid in zip(corners, all_ids):
            if mid not in self.layout_of or all_ids.count(mid) != 1:
                continue
            p = np.asarray(corner, dtype=np.float64).reshape(4, 2)
            if not np.isfinite(p).all():
                continue
            if _min_edge(p) < self.cfg.min_tag_edge_px:
                continue
            selected.append((mid, self.layout_of[mid].markers[mid].corners_xyz, p))
        if not selected:
            return None
        # Solve one target per frame: the layout owning the tag nearest the image centre. Only
        # well-resolved tags compete, so a small sheet seen from altitude does not displace the
        # large ground tags that measure height far more precisely.
        centre = self.K[:2, 2]
        resolved = [s for s in selected if _min_edge(s[2]) >= self.cfg.min_px_per_cell * TAG_CELLS]
        nearest = min(
            resolved or selected, key=lambda s: np.linalg.norm(s[2].mean(axis=0) - centre)
        )[0]
        layout = self.layout_of[nearest]
        selected = [s for s in selected if s[0] in layout.markers]
        # Drop whole tags, worst first, until one planar solve explains every remaining corner.
        # Corner-level RANSAC is avoided: OpenCV samples it with EPnP, which is unreliable on a
        # planar board and rejected good tags whenever the camera was tilted.
        while selected:
            solution = self._solve(selected)
            if solution is not None:
                rms, r, t, errors = solution
                if rms <= self.cfg.max_reprojection_px and np.max(errors) <= (
                    2 * self.cfg.max_reprojection_px
                ):
                    break
            # Do not silently reduce contradictory multi-tag evidence to one tag.
            if solution is None or len(selected) <= 2:
                return None
            worst = int(np.argmax(errors.reshape(-1, 4).max(axis=1)))
            selected = selected[:worst] + selected[worst + 1 :]
        else:
            return None
        t = t.reshape(3)
        return {
            "rvec": r,
            "tvec": t,
            "angle_x": float(np.arctan2(t[0], t[2])),
            "angle_y": float(np.arctan2(t[1], t[2])),
            "target_num": layout.target_num,
            "used_ids": [s[0] for s in selected],
            "num_markers_used": len(selected),
            "reproj_rmse_px": rms,
            "image_corners": [s[2] for s in selected],
        }
