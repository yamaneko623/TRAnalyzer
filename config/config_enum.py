from enum import StrEnum

class NormalizeMethod(StrEnum):
    """正規化方法"""
    DISTANCE = "distance"
    LOAD = "load"

class InterpolationMethod(StrEnum):
    """補間方法"""
    LINEAR = "linear"
    NEAREST = "nearest"
    # SPLINE = "spline"
    # AKIMA = "akina"
    # CUBIC = "cubic"

class QualityMethod(StrEnum):
    """品質計算方式"""
    DISTANCE = "distance"
    TIME = "time"
    HYBRID = "hybrid"

class StopMethod(StrEnum):
    """停止判定方法"""
    SPEED = "speed"
    GPS = "gps"
    AUTO = "auto"

class DatasetMode(StrEnum):
    """学習データ作成モード"""
    WALK = "walk"
    ACTUAL = "load"

class OutputFormat(StrEnum):
    """出力形式"""
    CSV = "csv"
    JSON = "json"
    PARQUET = "parquet"

