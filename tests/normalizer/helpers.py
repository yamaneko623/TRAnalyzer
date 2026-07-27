import pytest
from track.track_point import TrackPoint

def assert_normalization(
    point,
    *,
    index,
    source_index,
    ratio,
):
    assert point.normalization.index == index
    assert point.normalization.source_index == source_index
    assert point.normalization.ratio == pytest.approx(ratio)

def assert_normalization_source(
    point: TrackPoint,
    *,
    source_index: int,
    ratio: float,
) -> None:
    """
    正規化ポイントの補間元情報を確認する。

    Parameters
    ----------
    point:
        確認対象のTrackPoint
    source_index:
        補間元区間の開始ポイントインデックス
    ratio:
        補間元区間内の補間比率
    """
    assert (
        point.normalization.source_index
        == source_index
    )

    assert (
        point.normalization.ratio
        == pytest.approx(ratio)
    )

def assert_quality(
    point,
    *,
    is_measured,
    interpolation_distance,
    interpolation_time,
):
    assert (
        point.quality.is_measured
        == is_measured
    )

    assert (
        point.quality.interpolation_distance
        == pytest.approx(interpolation_distance)
    )

    assert (
        point.quality.interpolation_time
        == pytest.approx(interpolation_time)
    )

def assert_quality_interpolation_distance(
    points,
    *,
    interpolation_distances        
):
    for i,interpolation_distance in enumerate(interpolation_distances):
        assert ( points[i].quality.interpolation_distance == interpolation_distance)

def assert_quality_interpolation_time(
    points,
    *,
    interpolation_times        
):
    for i,interpolation_time in enumerate(interpolation_times):
        assert ( points[i].quality.interpolation_time == interpolation_time)

