from dataclasses import dataclass, field
from datetime import datetime

from .geometry import Geometry
from .sensor import Sensor
from .feature import Feature
from .quality import Quality
from .state import State
from .normalization_info import NormalizationInfo

@dataclass
class NormalizedTrackPoint:
    """
    正規化済みトラックポイント
    Normalizerの出力データ。
    FeatureGenerator・FatigueCalculator・AI学習・Simulatorで
    共通利用する。
    """
    time: datetime | None = None
    geometry: Geometry = field(default_factory=Geometry)
    sensor: Sensor = field(default_factory=Sensor)
    feature: Feature = field(default_factory=Feature)
    quality: Quality = field(default_factory=Quality)
    state: State = field(default_factory=State)
    normalization: NormalizationInfo = field(
        default_factory=NormalizationInfo
    )