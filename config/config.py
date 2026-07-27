from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any
from copy import deepcopy
import yaml
from enum import StrEnum
from config.config_enum import NormalizeMethod


from .config_enum import (
    NormalizeMethod,
    InterpolationMethod,
    QualityMethod,
    StopMethod,
    DatasetMode,
    OutputFormat,
)

class ConfigError(Exception):
    """設定エラー"""
    pass

# ----------------------------------------------------------
# Normalizer
# ----------------------------------------------------------
@dataclass
class LoadConfig:
    """負荷計算係数"""
    horizontal_weight: float = 1.0
    uphill_weight: float = 8.0
    downhill_weight: float = 3.0

@dataclass
class InterpolationConfig:
    """補間方法"""
    position: InterpolationMethod
    elevation: InterpolationMethod
    time: InterpolationMethod
    heart_rate: InterpolationMethod
    cadence: InterpolationMethod

@dataclass
class NormalizerConfig:
    """Normalizer設定"""
    method: NormalizeMethod
    distance_interval: float
    load_interval: float
    load: LoadConfig
    interpolation: InterpolationConfig    

# ----------------------------------------------------------
# Quality
# ----------------------------------------------------------
@dataclass
class QualityConfig:
    """品質評価設定"""
    max_interpolation_distance: float = 30.0
    max_interpolation_time: float = 20
    minimum_quality: float = 0.6

# ----------------------------------------------------------
# Fatigue
# ----------------------------------------------------------
@dataclass
class FatigueConfig:
    """疲労計算設定"""
    resting_hr: int = 45
    max_hr: int = 175

# ----------------------------------------------------------
# Feature
# ----------------------------------------------------------
@dataclass
class FeatureConfig:
    """特徴量生成設定"""
    slope_window: float = 20.0
    curvature_window: float = 30.0
    smoothing_window: int = 5

# ----------------------------------------------------------
# Stop
# ----------------------------------------------------------
@dataclass
class StopConfig:
    """停止判定設定"""
    method: StopMethod
    speed_threshold: float
    stop_time: int

# ----------------------------------------------------------
# Dataset
# ----------------------------------------------------------
@dataclass
class DatasetConfig:
    """学習データ生成設定"""
    mode: DatasetMode
    remove_stop_points: bool
    minimum_speed: float

# ----------------------------------------------------------
# Output
# ----------------------------------------------------------
@dataclass
class OutputConfig:
    """出力設定"""
    format: OutputFormat
    save_normalized_track: bool
    export_csv: bool

# ----------------------------------------------------------
# Debug
# ----------------------------------------------------------
@dataclass
class DebugConfig:
    """デバッグ設定"""
    enabled: bool = False
    save_quality_graph: bool = False

def get_value[T](
    data,
    path,
    default: T
) -> T:
    """
    ネストされた設定値取得

    例:
    get_value(
        data,
        "normalizer.interpolation.cadence",
        "linear"
    )
    """

    keys = path.split(".")

    value = data

    for key in keys:
        if key not in value:
            return default

        value = value[key]

    return value

# ----------------------------------------------------------
# Main Config
# ----------------------------------------------------------
@dataclass
class Config:
    """
    システム全体設定
    """
    version: float
    normalizer: NormalizerConfig
    quality: QualityConfig
    fatigue: FatigueConfig
    feature: FeatureConfig
    stop: StopConfig
    dataset: DatasetConfig
    output: OutputConfig
    debug: DebugConfig

    # ----------------------------------------------
    # Load
    # ----------------------------------------------
    @classmethod
    def load(cls, filename: str | Path) -> "Config":
        with open(filename, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        config = cls.from_dict(data)
        config.validate()
        return config

    # ----------------------------------------------
    # Validate
    # ----------------------------------------------
    def validate(self):
        if self.normalizer.distance_interval <= 0:
            raise ConfigError(
                "distance_interval must be greater than zero"
            )
        if self.normalizer.load_interval <= 0:
            raise ConfigError(
                "load_interval must be greater than zero"
            )
        if self.fatigue.max_hr <= self.fatigue.resting_hr:
            raise ConfigError(
                "max_hr must be greater than resting_hr"
            )
        if not 0 <= self.quality.minimum_quality <= 1:
            raise ConfigError(
                "minimum_quality must be 0-1"
            )
        if self.stop.speed_threshold < 0:
            raise ConfigError(
                "speed_threshold must be positive"
            )
        if self.stop.stop_time <= 0:
            raise ConfigError(
                "stop_time must be positive"
            )
        
    # ----------------------------------------------
    # Clone
    # ----------------------------------------------
    def clone(self) -> "Config":
        return deepcopy(self)

    # ----------------------------------------------
    # Dict変換
    # ----------------------------------------------
    def to_dict(self) -> dict[str, Any]:
        def convert(obj):
            if isinstance(obj, StrEnum):
                return obj.value
            if hasattr(obj, "__dataclass_fields__"):
                return {
                    k: convert(v)
                    for k, v in asdict(obj).items()
                }

            if isinstance(obj, dict):
                return {
                    k: convert(v)
                    for k, v in obj.items()
                }

            return obj


        return convert(self)

    # ----------------------------------------------
    # Dictから生成
    # ----------------------------------------------
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Config":
        return cls(
            version=data["version"],
            normalizer=NormalizerConfig(
                method=NormalizeMethod(
                    get_value(data,"normalizer.method",NormalizeMethod.DISTANCE.value)
                ),
                distance_interval=get_value(data,"normalizer.distance_interval",5.0),
                load_interval=get_value(data,"normalizer.load_interval",20.0),
                load=LoadConfig(
                    **get_value(
                        data,
                        "normalizer.load",
                        {}
                    )
                ),
                interpolation=InterpolationConfig(
                    position=InterpolationMethod(
                        get_value(data,"normalizer.interpolation.position",InterpolationMethod.LINEAR.value)
                    ),
                    elevation=InterpolationMethod(
                        get_value(data,"normalizer.interpolation.elevation",InterpolationMethod.LINEAR.value)
                    ),
                    time=InterpolationMethod(
                        get_value(data,"normalizer.interpolation.time",InterpolationMethod.LINEAR.value)
                    ),
                    heart_rate=InterpolationMethod(
                        get_value(data,"normalizer.interpolation.heart_rate",InterpolationMethod.LINEAR.value)
                    ),
                    cadence=InterpolationMethod(
                        get_value(data,"normalizer.interpolation.cadence",InterpolationMethod.LINEAR.value)
                    ),
                )
            ),
            quality=QualityConfig(
                **get_value(
                    data,
                    "quality",
                    {}
                )
            ),
            fatigue=FatigueConfig(
                **get_value(
                    data,
                    "fatigue",
                    {}
                )
            ),
            feature=FeatureConfig(
                **get_value(
                    data,
                    "feature",
                    {}
                )
            ),
            stop=StopConfig(
                method=StopMethod(
                    get_value(data,"stop.method",StopMethod.SPEED.value)
                ),
                speed_threshold=get_value(data,"stop.speed_threshold",0.4),
                stop_time=get_value(data,"stop.stop_time",60)
            ),
            dataset=DatasetConfig(
                mode=DatasetMode(
                    get_value(data,"dataset.mode",DatasetMode.WALK.value)
                ),
                remove_stop_points= get_value(data,"dataset.remove_stop_points",True),
                minimum_speed= get_value(data,"dataset.minimum_speed",0.3)

            ),
            output=OutputConfig(
                format=OutputFormat(
                    get_value(data,"output.format",OutputFormat.CSV.value)
                ),
                save_normalized_track=get_value(data,"output.save_normalized_track",True),
                export_csv=get_value(data,"output.export_csv",True)
            ),
            debug=DebugConfig(
                **get_value(
                    data,
                    "debug",
                    {}
                )
            )
        )

    # ----------------------------------------------
    # 表示
    # ----------------------------------------------
    def print(self):
        print(self)

    def __str__(self):
        return yaml.dump(
            self.to_dict(),
            allow_unicode=True,
            sort_keys=False
        )

    """システム設定"""
    quality: QualityConfig
    fatigue: FatigueConfig
    feature: FeatureConfig
    stop: StopConfig
    dataset: DatasetConfig
    output: OutputConfig
    debug: DebugConfig

    @classmethod
    def load(cls, filename: str | Path) -> "Config":
        with open(filename, encoding="utf-8") as fp:
            yml: dict[str, Any] = yaml.safe_load(fp)
        return cls(
            version=yml["version"],
            normalizer=NormalizerConfig(
                method=NormalizeMethod(
                    yml["normalizer"]["method"]
                ),
                distance_interval=yml["normalizer"]["distance_interval"],                
                load_interval=yml["normalizer"]["load_interval"],
                load=LoadConfig(**yml["normalizer"]["load"]),
                interpolation=InterpolationConfig(
                    **yml["normalizer"]["interpolation"]
                ),
            ),

            quality=QualityConfig(**yml["quality"]),
            fatigue=FatigueConfig(**yml["fatigue"]),
            feature=FeatureConfig(**yml["feature"]),
            stop=StopConfig(**yml["stop"]),
            dataset=DatasetConfig(**yml["dataset"]),
            output=OutputConfig(**yml["output"]),
            debug=DebugConfig(**yml["debug"]),
        )