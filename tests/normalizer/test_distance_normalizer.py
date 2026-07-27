import pytest

from track.track import Track, NormalizedTrack
from track.track_point import TrackPoint
from datetime import datetime, timedelta

from helpers import assert_normalization_source

def test_distance_normalization(normalizer,sample_track):
    """
    距離一定間隔正規化確認
    """
    result = normalizer.normalize(sample_track)
    assert len(result.points) == 5

    # 始点
    assert ( result.points[0].normalization.interpolated is False )

    # 補間点
    assert ( result.points[1].normalization.interpolated is True  )

    # 実測10m点
    assert ( result.points[2].normalization.interpolated is False )

    # 終点
    assert ( result.points[-1].normalization.interpolated is False )

def test_distance_normalization_keep_measured_points(normalizer):
    """
    実測点保持方式確認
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

    p0.distance = 0.0
    p1.distance = 20.0
    p2.distance = 40.0

    track = Track( points=[ p0, p1, p2 ] )

    result = normalizer.normalize(track)

    assert len(result.points) == 9

    # 実測点確認
    assert result.points[0].quality.is_measured
    assert result.points[4].quality.is_measured
    assert result.points[8].quality.is_measured

    # 距離確認
    distances = [
        p.geometry.distance
        for p in result.points
    ]

    assert distances == [
        0.0,
        5.0,
        10.0,
        15.0,
        20.0,
        25.0,
        30.0,
        35.0,
        40.0
    ]

def test_distance_normalization_interpolation_info(normalizer):
    """
    補間情報確認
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

    track = Track( points=[ p0, p1 ] )

    result = normalizer.normalize(track)

    assert len(result.points) == 5
    assert result.points[0].normalization.interpolated is False
    assert result.points[1].normalization.interpolated is True
    assert result.points[4].normalization.interpolated is False
    assert result.points[1].normalization.ratio == 0.25

def test_distance_normalization_interval(normalizer):
    """
    distance_interval反映確認
    """
    p0 = TrackPoint(
        latitude=35.0,
        longitude=139.0
    )

    p1 = TrackPoint(
        latitude=35.0003,
        longitude=139.0003
    )

    p0.distance = 0
    p1.distance = 30

    track = Track( points=[ p0, p1 ] )

    result = normalizer.normalize(track)
    distances = [
        p.geometry.distance
        for p in result.points
    ]

    assert distances == [
        0,
        5,
        10,
        15,
        20,
        25,
        30        
    ]

def test_distance_normalization_source_index(normalizer):
    """
    source_index設定確認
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

    track = Track( points=[ p0, p1 ] )

    result = normalizer.normalize(track)

    assert len(result.points) == 5

    assert_normalization_source(result.points[0],source_index=0,ratio=0.00) # 0m
    assert_normalization_source(result.points[1],source_index=0,ratio=0.25) # 5m
    assert_normalization_source(result.points[2],source_index=0,ratio=0.50) # 10m
    assert_normalization_source(result.points[3],source_index=0,ratio=0.75) # 15m
    assert_normalization_source(result.points[4],source_index=1,ratio=0.00) # 20m（元データ）

def test_distance_normalization_end_less_than_interval(normalizer):
    """
    最終距離がinterval未満の場合
    不要な補間点を生成しない
    """
    p0 = TrackPoint(
        latitude=35.0,
        longitude=139.0
    )

    p1 = TrackPoint(
        latitude=35.00003,
        longitude=139.00003
    )

    p0.distance = 0.0
    p1.distance = 3.0

    track = Track( points=[ p0, p1 ] )

    result = normalizer.normalize(track)

    distances = [
        p.geometry.distance
        for p in result.points
    ]

    assert distances == [
        0.0,
        3.0
    ]

    assert result.points[0].normalization.interpolated is False
    assert result.points[1].normalization.interpolated is False

def test_distance_normalization_end_exact_interval(normalizer):
    """
    最終距離がintervalの倍数の場合、
    最終実測点を二重追加しないことを確認
    """
    p0 = TrackPoint(
        latitude=35.0,
        longitude=139.0
    )

    p1 = TrackPoint(
        latitude=35.0001,
        longitude=139.0001
    )

    p0.distance = 0.0
    p1.distance = 10.0

    track = Track( points=[ p0, p1 ] )

    result = normalizer.normalize(track)

    distances = [
        p.geometry.distance
        for p in result.points
    ]

    assert distances == [
        0.0,
        5.0,
        10.0
    ]

    # 最終点は実測点
    last = result.points[-1]

    assert last.quality.is_measured
    assert last.normalization.interpolated is False
    assert_normalization_source( last ,source_index=1,ratio=0.0 )
    # assert last.normalization.source_index == 1
    # assert last.normalization.ratio == 0.0

def test_distance_normalization_missing_distance(normalizer):
    """
    distance方式で距離情報が欠落している場合
    ValueErrorになることを確認
    """
    p0 = TrackPoint(
        latitude=35.0,
        longitude=139.0
    )

    p1 = TrackPoint(
        latitude=35.0001,
        longitude=139.0001
    )

    p0.distance = 0.0
    p1.distance = None

    track = Track( points=[ p0, p1 ] )

    with pytest.raises(ValueError):
        normalizer.normalize(track)

def test_distance_normalization_quality_measured_flag( normalizer ):
    """
    実測点と補間点の品質フラグ確認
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

    track = Track( points=[ p0, p1 ] )

    result = normalizer.normalize(track)

    assert len(result.points) == 5

    actual = [
        point.quality.is_measured
        for point in result.points
    ]

    assert actual == pytest.approx([
        True,            # 0m 実測
        False,           # 5m 補間
        False,           # 10m 補間
        False,           # 15m 補間
        True,            # 20m 実測
    ])

    actual = [
        point.normalization.interpolated
        for point in result.points
    ]

    assert actual == pytest.approx([
        False,            # 0m 実測
        True,             # 5m 補間
        True,             # 10m 補間
        True,             # 15m 補間
        False,            # 20m 実測
    ])

    # # 0m 実測
    assert result.points[0].quality.is_measured is True
    assert result.points[0].normalization.interpolated is False

    # # 5m 補間
    assert result.points[1].quality.is_measured is False
    assert result.points[1].normalization.interpolated is True

    # # 10m 補間
    assert result.points[2].quality.is_measured is False
    assert result.points[2].normalization.interpolated is True

    # # 15m 補間
    assert result.points[3].quality.is_measured is False
    assert result.points[3].normalization.interpolated is True

    # # 20m 実測
    assert result.points[4].quality.is_measured is True
    assert result.points[4].normalization.interpolated is False

def test_distance_normalization_interpolation_distance( normalizer ):
    """
    補間元区間距離が正しく記録されることを確認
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

    track = Track( points=[ p0, p1 ] )

    result = normalizer.normalize(track)

    assert len(result.points) == 5

    actual = [
        point.quality.interpolation_distance
        for point in result.points
    ]

    assert actual == pytest.approx([
        0.0,            # 実測点
        20.0,           # 補間点
        20.0,           # 補間点
        20.0,           # 補間点
        0.0,            # 実測点
    ])

def test_distance_normalization_interpolation_time( normalizer ):
    """
    補間時間が正しく記録されることを確認
    """
    p0 = TrackPoint(
        latitude=35.0,
        longitude=139.0
    )

    p1 = TrackPoint(
        latitude=35.0002,
        longitude=139.0002
    )

    start = datetime(2026, 1, 1, 10, 0, 0)

    p0.timestamp = start
    p1.timestamp = start + timedelta( seconds=100 )

    p0.distance = 0.0
    p1.distance = 20.0

    track = Track( points=[ p0, p1 ] )

    result = normalizer.normalize(track)

    assert len(result.points) == 5

    actual = [
        point.quality.interpolation_time
        for point in result.points
    ]

    assert actual == pytest.approx([
        0.0,            # 実測点
        100.0,          # 補間点
        100.0,          # 補間点
        100.0,          # 補間点
        0.0,            # 実測点
    ])


