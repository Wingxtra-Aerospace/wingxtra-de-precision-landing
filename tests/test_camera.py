import pytest

from wingxtra_pl.camera import capture_time


def test_driver_timestamp_moves_capture_back_by_its_age():
    # Buffer stamped 70 ms before its own clock's "now"; receipt at monotonic 100.
    assert capture_time(4622.930, 4623.000, 100.0) == pytest.approx(99.930)


@pytest.mark.parametrize("stamp", [0, -1, 4623.5, 4600.0])
def test_missing_future_or_stale_timestamps_fall_back_to_receipt(stamp):
    assert capture_time(stamp, 4623.0, 100.0) == 100.0
