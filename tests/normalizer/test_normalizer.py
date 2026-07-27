"""
Normalizer 基本テスト

現在はNormalizerの骨格確認用。
距離正規化・負荷正規化のテストは
実装後に追加する。
"""

import pytest

from config.config import Config
from config.config_enum import NormalizeMethod

from normalizer.normalizer import Normalizer
from normalizer.interpolator import Interpolator
from track.track import Track, NormalizedTrack
from track.track_point import TrackPoint
from track.geometry import Geometry
from datetime import datetime, timedelta

# =====================================================
# Test
# =====================================================
def test_create_normalizer(normalizer):
    """
    Normalizerが生成できること
    """
    assert normalizer is not None

def test_normalizer_has_config(normalizer):
    """
    config保持確認
    """
    assert normalizer.config is not None

def test_normalizer_has_interpolator(normalizer):
    """
    interpolator保持確認
    """
    assert normalizer.interpolator is not None

def test_normalize_none(normalizer):
    """
    normalizeは現在未実装であること

    実装後、このテストは変更する
    """
    with pytest.raises(NotImplementedError):
        normalizer.normalize(None)

def test_normalize_returns_normalized_track(normalizer):
    """
    normalize() の戻り値が
    NormalizedTrackになることを確認

    distance/load実装後に有効化する
    """
    track = Track()
    result = normalizer.normalize(track)
    assert isinstance(
        result,
        NormalizedTrack
    )

def test_normalize_none(normalizer):
    """
    Noneを渡した場合はValueError
    """
    with pytest.raises(ValueError):
        normalizer.normalize(None)

def test_normalize_empty_track(normalizer):
    track = Track()
    result = normalizer.normalize(track)
    assert isinstance(
        result,
        NormalizedTrack
    )
    assert len(result.points) == 0

def test_normalize_single_point(normalizer):
    p = TrackPoint(
        latitude=35.0,
        longitude=139.0
    )
    p.distance = 0.0
    track = Track(points=[p])
    result = normalizer.normalize(track)
    assert len(result.points) == 1

def test_normalize_without_distance(normalizer):
    p = TrackPoint(
        latitude=35.0,
        longitude=139.0
    )
    track = Track(points=[p])
    with pytest.raises(ValueError):
        normalizer.normalize(track)

def test_normalize_distance_reverse(normalizer):
    """
    distanceが逆転している場合は
    ValueErrorになることを確認
    """
    p0 = TrackPoint(
        latitude=35.0000,
        longitude=139.0000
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
    p2.distance = 10.0

    track = Track(
        points=[
            p0,
            p1,
            p2
        ]
    )

    with pytest.raises(ValueError):
        normalizer.normalize(track)

def test_quality_scores(normalizer):
    """
    Qualityの初期値確認

    ・実測点 generation_score = 1.0
    ・補間点 generation_score = 0.9
    ・analysis_score 初期値 = 1.0
    ・score が generation × analysis を返すこと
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

    # 0m（実測）
    measured = result.points[0]

    assert measured.quality.is_measured is True
    assert measured.quality.generation_score == 1.0
    assert measured.quality.analysis_score == 1.0
    assert measured.quality.score == 1.0

    # 5m（補間）
    interpolated = result.points[1]

    assert interpolated.quality.is_measured is False
    assert interpolated.quality.generation_score == 0.9
    assert interpolated.quality.analysis_score == 1.0
    assert interpolated.quality.score == 0.9

    # analysis_score変更でscoreが変化すること
    interpolated.quality.analysis_score = 0.5

    assert interpolated.quality.generation_score == 0.9
    assert interpolated.quality.analysis_score == 0.5
    assert interpolated.quality.score == 0.45

def test_track_point_has_cumulative_load():
    """
    TrackPointにcumulative_loadが存在すること
    """
    point = TrackPoint(
        latitude=35.0,
        longitude=139.0
    )

    assert hasattr(
        point,
        "cumulative_load"
    )
    assert point.cumulative_load is None

def test_geometry_has_cumulative_load():
    geometry = Geometry()

    assert hasattr(
        geometry,
        "cumulative_load"
    )
    assert geometry.cumulative_load == 0.0

def test_interpolator_cumulative_load():
    p1 = TrackPoint(
        latitude=35.0,
        longitude=139.0
    )

    p2 = TrackPoint(
        latitude=35.0001,
        longitude=139.0001
    )

    p1.cumulative_load = 0.0
    p2.cumulative_load = 10.0

    result = Interpolator().interpolate(
        p1,
        p2,
        0.5
    )
    assert result.geometry.cumulative_load == 5.0

