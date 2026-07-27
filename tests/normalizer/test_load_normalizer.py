import pytest

from track.track import Track
from track.track_point import TrackPoint
from datetime import datetime, timedelta

from helpers import assert_normalization_source,assert_normalization,assert_quality_interpolation_distance, assert_quality_interpolation_time


def test_normalize_without_cumulative_load(load_normalizer):
    """
    cumulative_loadが設定されていない場合
    ValueError
    """
    p = TrackPoint(
        latitude=35.0,
        longitude=139.0
    )

    track = Track( points=[p] )

    with pytest.raises(ValueError):
        load_normalizer.normalize(track)

def test_normalize_cumulative_load_reverse(load_normalizer):
    """
    cumulative_loadが逆転している場合
    ValueError
    """
    p0 = TrackPoint(
        latitude=35.0,
        longitude=139.0
    )

    p1 = TrackPoint(
        latitude=35.0001,
        longitude=139.0001
    )

    p2 = TrackPoint(
        latitude=35.0002,
        longitude=139.0002
    )

    p0.cumulative_load = 0.0
    p1.cumulative_load = 10.0
    p2.cumulative_load = 5.0

    track = Track( points=[ p0, p1, p2 ] )

    with pytest.raises(ValueError):
        load_normalizer.normalize(track)

def test_normalize_cumulative_load_missing_middle(load_normalizer):
    """
    中間点だけcumulative_loadが欠損
    """
    p0 = TrackPoint(
        latitude=35.0,
        longitude=139.0
    )

    p1 = TrackPoint(
        latitude=35.0001,
        longitude=139.0001
    )

    p2 = TrackPoint(
        latitude=35.0002,
        longitude=139.0002
    )

    p0.cumulative_load = 0.0
    p1.cumulative_load = None
    p2.cumulative_load = 10.0

    track = Track( points=[ p0, p1, p2 ] )

    with pytest.raises(ValueError):
        load_normalizer.normalize(track)

def test_load_normalization_interval( load_normalizer):
    """
    load一定間隔正規化確認
    """
    p0 = TrackPoint(
        latitude=35.0,
        longitude=139.0
    )

    p1 = TrackPoint(
        latitude=35.0002,
        longitude=139.0002
    )

    p0.cumulative_load = 0.0
    p1.cumulative_load = 20.0

    track = Track( points=[ p0, p1 ] )

    result = load_normalizer.normalize(track)

    loads = [
        p.feature.cumulative_load
        for p in result.points
    ]

    assert loads == [
        0.0,
        5.0,
        10.0,
        15.0,
        20.0
    ]

def test_load_normalization_source_index_and_ratio(
    load_normalizer
):
    """
    LOAD方式でsource_indexとratioが
    補間元区間に基づいて設定されることを確認する。
    """
    points = [
        TrackPoint(
            latitude=35.0,
            longitude=139.0,
            cumulative_load=0.0,
        ),
        TrackPoint(
            latitude=35.001,
            longitude=139.001,
            cumulative_load=7.0,
        ),
        TrackPoint(
            latitude=35.002,
            longitude=139.002,
            cumulative_load=20.0,
        ),
    ]

    track = Track(points=points)

    result = load_normalizer.normalize(track)
    normalized_points = result.points

    loads = [
        point.feature.cumulative_load
        for point in normalized_points
    ]

    assert loads == pytest.approx([
        0.0,
        5.0,
        10.0,
        15.0,
        20.0,
    ])

    # Load 0
    assert_normalization_source(normalized_points[0], source_index=0, ratio=0.0)

    # Load 5：0～7の区間
    assert_normalization_source( normalized_points[1], source_index=0, ratio=5.0 / 7.0 )

    # Load 10：7～20の区間
    assert_normalization_source( normalized_points[2], source_index=1, ratio=3.0 / 13.0 )

    # Load 15：7～20の区間
    assert_normalization_source( normalized_points[3], source_index=1, ratio=8.0 / 13.0 )

    # Load 20：最終実測点
    assert_normalization_source( normalized_points[4], source_index=2, ratio=0.0 )

def test_load_normalization_keeps_final_point(
    load_normalizer
):
    """
    最終cumulative_loadが正規化間隔上にない場合でも、
    最終実測点が追加されることを確認する。
    """
    p0 = TrackPoint(
        latitude=35.0,
        longitude=139.0,
        cumulative_load=0.0,
    )

    p1 = TrackPoint(
        latitude=35.001,
        longitude=139.001,
        cumulative_load=18.0,
    )

    track = Track(
        points=[p0, p1]
    )

    result = load_normalizer.normalize(track)

    loads = [
        point.feature.cumulative_load
        for point in result.points
    ]

    assert loads == pytest.approx([
        0.0,
        5.0,
        10.0,
        15.0,
        18.0,
    ])

    last = result.points[-1]

    assert_normalization( last, index=4 ,source_index=1, ratio=0.00)
    # assert last.normalization.index == 4
    # assert_normalization_source( last ,source_index=1,ratio=0.00)

def test_load_normalization_single_point(
    load_normalizer
):
    """
    LOAD方式で1点だけの場合、
    その点を実測点として保持することを確認する。
    """
    p0 = TrackPoint(
        latitude=35.0,
        longitude=139.0,
        elevation=100.0,
        timestamp=datetime(
            2026, 1, 1, 0, 0, 0
        ),
        cumulative_load=0.0,
    )

    track = Track(points=[p0])

    result = load_normalizer.normalize(track)

    assert len(result.points) == 1

    point = result.points[0]

    assert (
        point.feature.cumulative_load
        == pytest.approx(0.0)
    )
    assert_normalization( point, index=0 ,source_index=0, ratio=0.00)
    # assert point.normalization.index == 0
    # assert_normalization_source( point ,source_index=0,ratio=0.0)

def test_load_normalization_total_less_than_interval(
    load_normalizer
):
    """
    総負荷がload_interval未満でも、
    先頭点と最終実測点が保持されることを確認する。
    """
    p0 = TrackPoint(
        latitude=35.0,
        longitude=139.0,
        elevation=100.0,
        cumulative_load=0.0,
    )

    p1 = TrackPoint(
        latitude=35.001,
        longitude=139.001,
        elevation=110.0,
        cumulative_load=3.0,
    )

    track = Track(
        points=[p0, p1]
    )

    result = load_normalizer.normalize(track)

    assert len(result.points) == 2

    loads = [
        point.feature.cumulative_load
        for point in result.points
    ]

    assert loads == pytest.approx([
        0.0,
        3.0,
    ])

    first = result.points[0]
    assert_normalization( first, index=0 ,source_index=0, ratio=0.00)

    last = result.points[1]
    assert_normalization( last, index=1 ,source_index=1, ratio=0.00)

def test_load_normalization_quality_is_measured( load_normalizer):
    """
    LOAD方式で、実測点と補間点の
    quality.is_measuredが正しいことを確認する。
    """
    points = [
        TrackPoint(
            latitude=35.0000,
            longitude=139.0000,
            cumulative_load=0.0,
        ),
        TrackPoint(
            latitude=35.0010,
            longitude=139.0010,
            cumulative_load=10.0,
        ),
        TrackPoint(
            latitude=35.0020,
            longitude=139.0020,
            cumulative_load=20.0,
        ),
    ]

    track = Track(points=points)

    result = load_normalizer.normalize(track)
    normalized_points = result.points

    loads = [
        point.feature.cumulative_load
        for point in normalized_points
    ]

    assert loads == pytest.approx([
        0.0,
        5.0,
        10.0,
        15.0,
        20.0,
    ])

    assert [
        point.quality.is_measured
        for point in normalized_points
    ] == [
        True,   # 0：実測点
        False,  # 5：補間点
        True,   # 10：実測点
        False,  # 15：補間点
        True,   # 20：実測点
    ]

def test_load_normalization_interpolation_distance(
    load_normalizer
):
    """
    補間元区間距離が正しく記録されることを確認する。
    """
    p0 = TrackPoint(
        latitude=35.0,
        longitude=139.0
    )

    p1 = TrackPoint(
        latitude=35.0002,
        longitude=139.0002
    )

    p0.distance = 0.0
    p1.distance = 20.0

    p0.cumulative_load = 0.0
    p1.cumulative_load = 20.0

    track = Track(
        points=[p0, p1]
    )

    result = load_normalizer.normalize(track)

    assert len(result.points) == 5

    interpolation_distances =[
         0.0,        # 実測点
        20.0,        # 補間点
        20.0,        # 補間点
        20.0,        # 補間点
         0.0,        # 実測点
    ]
    assert_quality_interpolation_distance(result.points,interpolation_distances=interpolation_distances)

def test_load_normalization_interpolation_time(
    load_normalizer
):
    """
    補間元区間時間が正しく記録されることを確認する。
    """
    p0 = TrackPoint(
        latitude=35.0,
        longitude=139.0
    )

    p1 = TrackPoint(
        latitude=35.0002,
        longitude=139.0002
    )

    start = datetime(
        2026, 1, 1, 10, 0, 0
    )

    p0.timestamp = start
    p1.timestamp = (
        start
        + timedelta(seconds=100)
    )

    # 距離はQuality計算用
    p0.distance = 0.0
    p1.distance = 20.0

    # Load正規化用
    p0.cumulative_load = 0.0
    p1.cumulative_load = 20.0

    track = Track(
        points=[p0, p1]
    )

    result = load_normalizer.normalize(track)

    assert len(result.points) == 5

    interpolation_times =[
          0.0,        # 実測点
        100.0,        # 補間点
        100.0,        # 補間点
        100.0,        # 補間点
          0.0,        # 実測点
    ]
    assert_quality_interpolation_time(result.points,interpolation_times=interpolation_times)

    # # 実測点
    # assert (
    #     result.points[0]
    #     .quality
    #     .interpolation_time
    #     == 0.0
    # )

    # assert (
    #     result.points[4]
    #     .quality
    #     .interpolation_time
    #     == 0.0
    # )

    # # 補間点
    # assert (
    #     result.points[1]
    #     .quality
    #     .interpolation_time
    #     == 100.0
    # )

    # assert (
    #     result.points[2]
    #     .quality
    #     .interpolation_time
    #     == 100.0
    # )

    # assert (
    #     result.points[3]
    #     .quality
    #     .interpolation_time
    #     == 100.0
    # )