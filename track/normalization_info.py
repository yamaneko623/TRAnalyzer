from dataclasses import dataclass

@dataclass
class NormalizationInfo:
    """
    正規化情報
    Attributes
    ----------
    index : int
        正規化後インデックス
    source_index : int
        元TrackPointインデックス
    ratio : float
        source_index～source_index+1間の補間率
        0.0=実測点
        1.0=次の実測点
    interpolated : bool
        補間点ならTrue
    """
    index: int = 0
    source_index: int = 0
    ratio: float = 0.0
    interpolated: bool = False