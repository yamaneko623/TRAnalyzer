from dataclasses import dataclass
from typing import Optional

@dataclass
class Sensor:
    """
    センサ情報
    Attributes
    ----------
    heart_rate : Optional[int]
        心拍数 [bpm]
    cadence : Optional[int]
        ケイデンス [spm]
    speed : Optional[float]
        速度 [m/s]
    """
    heart_rate: Optional[int] = None
    cadence: Optional[int] = None
    speed: Optional[float] = None