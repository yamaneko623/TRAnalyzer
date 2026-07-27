from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class TrackPoint:
    """
    GPXの1トラックポイント

    GPXReaderが生成し、TrackAnalyzer・FatigueAnalyzerが
    順次解析結果を書き込む。
    """
    # =====================
    # GPXから取得
    # =====================
    latitude: float
    longitude: float

    elevation: Optional[float] = None
    timestamp: Optional[datetime] = None
    heart_rate: Optional[int] = None
    cadence: Optional[int] = None

    # =====================
    # TrackAnalyzerが計算
    # =====================
    distance: Optional[float] = None          # 累積距離(m)
    segment_distance: Optional[float] = None  # 前点からの距離(m)
    speed: Optional[float] = None             # m/s
    slope: Optional[float] = None             # 勾配(-0.3～0.3程度)
    cumulative_load: Optional[float] = None   # 累積解析負荷

    # =====================
    # FatigueAnalyzerが計算
    # =====================
    fatigue: Optional[float] = None           # 0～100
    hr_load: Optional[float] = None           # 0～1
    climb_load: Optional[float] = None        # 0～1
    speed_load: Optional[float] = None        # 0～1

    def __repr__(self):
        return (
            "TrackPoint("
            f"lat={self.latitude:.7f}, "
            f"lon={self.longitude:.7f}, "
            f"ele={self.elevation}, "
            f"time={self.timestamp}, "
            f"hr={self.heart_rate}, "
            f"cad={self.cadence}, "
            f"dist={self.distance}, "
            f"seg={self.segment_distance}, "
            f"spd={self.speed}, "
            f"slope={self.slope}, "
            f"cumulative_load={self.cumulative_load},"
            f"fatigue={self.fatigue}"
            ")"
        )
    