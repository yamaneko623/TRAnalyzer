import copy
import pytest

from config.config import Config
from config.config_enum import NormalizeMethod

from track.track_point import TrackPoint
from track.track import Track, NormalizedTrack

from normalizer.normalizer import Normalizer
from normalizer.interpolator import Interpolator

# =====================================================
# Fixture
# =====================================================
@pytest.fixture
def sample_track():
    p0 = TrackPoint(
        latitude=35.0000,
        longitude=139.0000
    )
    p0.distance = 0.0

    p1 = TrackPoint(
        latitude=35.0001,
        longitude=139.0001
    )
    p1.distance = 10.0

    p2 = TrackPoint(
        latitude=35.0002,
        longitude=139.0002
    )
    p2.distance = 20.0

    return Track(
        points=[
            p0,
            p1,
            p2
        ]
    )
@pytest.fixture
def config():
    """
    テスト用Config
    """
    return Config.load(
        "config/config.yaml"
    )

@pytest.fixture
def interpolator(config):
    """
    Interpolator
    """
    return Interpolator(config)

@pytest.fixture
def normalizer(config, interpolator):
    """
    Normalizer生成
    """
    return Normalizer(
        config,
        interpolator
    )

@pytest.fixture
def load_config(config):
    """
    LOAD方式テスト用Config。

    共通configを複製して、Normalizer設定だけ変更する。
    """
    load_config = copy.deepcopy(config)
    load_config.normalizer.method = NormalizeMethod.LOAD
    load_config.normalizer.load_interval = 5.0

    return load_config

@pytest.fixture
def load_normalizer(load_config, interpolator):
    """
    LOAD方式テスト用Normalizer。
    """
    return Normalizer(load_config, interpolator)
