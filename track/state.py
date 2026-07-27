from dataclasses import dataclass
from typing import Optional

@dataclass
class State:
    """
    解析結果
    Attributes
    ----------
    fatigue : Optional[float]
        疲労度 (0～100)
    is_stop : bool
        停止中
    is_rest : bool
        休憩中
    """
    fatigue: Optional[float] = None
    is_stop: bool = False
    is_rest: bool = False