from dataclasses import dataclass
from typing import Optional

@dataclass
class Feature:
    """
    特徴量
    FeatureGeneratorで計算する
    """
    slope: Optional[float] = None
    heading: Optional[float] = None
    curvature: Optional[float] = None
    climb_rate: Optional[float] = None
    descent_rate: Optional[float] = None

    # 区間負荷
    load: Optional[float] = None
    # 累積負荷
    cumulative_load: Optional[float] = None
