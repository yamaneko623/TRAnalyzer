from dataclasses import dataclass

@dataclass
class Geometry:
    """
    位置情報
    Attributes
    ----------
    latitude : float
        緯度 [deg]
    longitude : float
        経度 [deg]
    elevation : float
        標高 [m]
    distance : float
        スタートからの累積距離 [m]
    segment_distance: float
        
    elapsed_time : float
        スタートからの経過時間 [sec]
    """
    latitude: float = 0.0
    longitude: float = 0.0
    elevation: float = 0.0
    distance: float = 0.0
    segment_distance: float = 0.0
    elapsed_time: float = 0.0
    cumulative_load: float = 0.0