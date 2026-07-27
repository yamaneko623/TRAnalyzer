"""
Interpolator 単体テスト
"""

import pytest

from datetime import datetime, timedelta

from track.track_point import TrackPoint
from normalizer.interpolator import Interpolator


def create_track_point(
    lat,
    lon,
    ele,
    distance,
    timestamp,
    hr,
    cadence,
    speed
):
    point = TrackPoint(
        latitude=lat,
        longitude=lon
    )

    point.elevation = ele
    point.distance = distance

    point.timestamp = timestamp

    point.heart_rate = hr
    point.cadence = cadence

    point.speed = speed

    return point


# --------------------------------------------------
# fixture
# --------------------------------------------------
@pytest.fixture
def interpolator():

    return Interpolator()

@pytest.fixture
def points():
    p1 = create_track_point(
        lat=35.0000000,
        lon=139.0000000,
        ele=100.0,
        distance=0.0,
        timestamp=datetime(2025,1,1,10,0,0),
        hr=100,
        cadence=60,
        speed=1.0
    )

    p2 = create_track_point(
        lat=35.0010000,
        lon=139.0020000,
        ele=200.0,
        distance=100.0,
        timestamp=datetime(2025,1,1,10,10,0),
        hr=120,
        cadence=80,
        speed=2.0
    )

    return p1, p2

# --------------------------------------------------
# geometry
# --------------------------------------------------
def test_geometry_interpolation(
    interpolator,
    points
):
    p1, p2 = points

    result = interpolator.interpolate(
        p1,
        p2,
        0.5
    )

    assert result.geometry.latitude == pytest.approx(
        35.0005
    )

    assert result.geometry.longitude == pytest.approx(
        139.001
    )

    assert result.geometry.elevation == pytest.approx(
        150.0
    )

    assert result.geometry.distance == pytest.approx(
        50.0
    )

# --------------------------------------------------
# timestamp
# --------------------------------------------------
def test_timestamp_interpolation(
    interpolator,
    points
):
    p1, p2 = points

    result = interpolator.interpolate(
        p1,
        p2,
        0.5
    )

    assert result.time == datetime(
        2025,
        1,
        1,
        10,
        5,
        0
    )

# --------------------------------------------------
# sensor
# --------------------------------------------------
def test_sensor_interpolation(
    interpolator,
    points
):
    p1, p2 = points

    result = interpolator.interpolate(
        p1,
        p2,
        0.5
    )

    assert result.sensor.heart_rate == pytest.approx(
        110
    )

    assert result.sensor.cadence == pytest.approx(
        70
    )

    assert result.sensor.speed == pytest.approx(
        1.5
    )

# --------------------------------------------------
# normalization
# --------------------------------------------------
def test_normalization_info(
    interpolator,
    points
):
    p1, p2 = points

    result = interpolator.interpolate(
        p1,
        p2,
        0.5
    )

    assert result.normalization.interpolated is True
    assert result.normalization.ratio == 0.5

# --------------------------------------------------
# endpoint
# --------------------------------------------------
def test_start_point(
    interpolator,
    points
):
    p1, p2 = points

    result = interpolator.interpolate(
        p1,
        p2,
        0.0
    )

    assert result.geometry.latitude == p1.latitude
    assert result.quality.is_measured is True

def test_end_point(
    interpolator,
    points
):
    p1, p2 = points

    result = interpolator.interpolate(
        p1,
        p2,
        1.0
    )

    assert result.geometry.latitude == p2.latitude
    assert result.quality.is_measured is True

# --------------------------------------------------
# error
# --------------------------------------------------
def test_invalid_ratio(
    interpolator,
    points
):
    p1, p2 = points

    with pytest.raises(ValueError):
        interpolator.interpolate(
            p1,
            p2,
            1.5
        )