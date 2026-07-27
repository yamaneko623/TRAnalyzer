"""
track.py

トラックデータクラス

GPXReader、Normalizer、FeatureGenerator、
FatigueCalculator、Simulatorなどで共通利用する。
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from .track_point import TrackPoint
from .normalized_track_point import NormalizedTrackPoint


# ----------------------------------------------------------
# Track Metadata
# ----------------------------------------------------------
@dataclass
class TrackMetadata:
    """
    山行全体のメタ情報

    Attributes
    ----------
    name : str
        GPX名または山行名
    file_name : str
        GPXファイル名
    start_time : datetime | None
        山行開始時刻
    end_time : datetime | None
        山行終了時刻
    total_distance : float
        累積距離 [m]
    total_time : float
        総時間 [sec]
    moving_time : float
        移動時間 [sec]
    stopped_time : float
        停止時間 [sec]
    total_ascent : float
        累積登り [m]
    total_descent : float
        累積下り [m]
    minimum_elevation : float
        最低標高 [m]
    maximum_elevation : float
        最高標高 [m]
    point_count : int
        TrackPoint数
    has_heart_rate : bool
        心拍データ有無
    has_cadence : bool
        ケイデンス有無
    has_speed : bool
        速度データ有無
    """
    name: str = ""
    file_name: str = ""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    total_distance: float = 0.0
    total_time: float = 0.0
    moving_time: float = 0.0
    stopped_time: float = 0.0
    total_ascent: float = 0.0
    total_descent: float = 0.0
    minimum_elevation: float = 0.0
    maximum_elevation: float = 0.0
    point_count: int = 0
    has_heart_rate: bool = False
    has_cadence: bool = False
    has_speed: bool = False


# ----------------------------------------------------------
# Original Track
# ----------------------------------------------------------
@dataclass
class Track:
    """
    GPXReaderが生成する元トラック

    Attributes
    ----------
    metadata : TrackMetadata
        山行全体情報

    points : list[TrackPoint]
        元TrackPoint列
    """
    metadata: TrackMetadata = field(default_factory=TrackMetadata)
    points: list[TrackPoint] = field(default_factory=list)

# ----------------------------------------------------------
# Normalized Track
# ----------------------------------------------------------
@dataclass
class NormalizedTrack:
    """
    Normalizerが生成する正規化済みトラック
    Attributes
    ----------
    metadata : TrackMetadata
        山行全体情報
    points : list[NormalizedTrackPoint]
        正規化済みTrackPoint列
    """
    metadata: TrackMetadata = field(default_factory=TrackMetadata)
    points: list[NormalizedTrackPoint] = field(default_factory=list)
    