"""
interpolator.py

TrackPoint間の線形補間を行う
"""

from datetime import timedelta

from track.track_point import TrackPoint
from track.normalized_track_point import NormalizedTrackPoint


class Interpolator:
    """
    TrackPoint補間クラス

    2つのTrackPoint間から
    NormalizedTrackPointを生成する。

    ratio:
        0.0 -> p1
        1.0 -> p2
    """
    def __init__(self, config=None):
        """
        Interpolator初期化

        Parameters
        ----------
        config:
            設定クラス
            現在は未使用
            将来の補間方式設定用
        """

        self.config = config

    def interpolate(
        self,
        p1: TrackPoint,
        p2: TrackPoint,
        ratio: float
    ) -> NormalizedTrackPoint:
        """
        線形補間

        Parameters
        ----------
        p1:
            補間開始点
        p2:
            補間終了点
        ratio:
            補間率 0～1

        Returns
        -------
        NormalizedTrackPoint
        """
        if ratio < 0.0 or ratio > 1.0:
            raise ValueError(
                "ratio must be between 0 and 1"
            )

        result = NormalizedTrackPoint()

        # -------------------------
        # Geometry
        # -------------------------
        result.geometry.latitude = self._lerp(
            p1.latitude,
            p2.latitude,
            ratio
        )

        result.geometry.longitude = self._lerp(
            p1.longitude,
            p2.longitude,
            ratio
        )

        result.geometry.elevation = self._lerp_optional(
            p1.elevation,
            p2.elevation,
            ratio
        )

        result.geometry.distance = self._lerp_optional(
            p1.distance,
            p2.distance,
            ratio
        )

        result.geometry.cumulative_load = self._lerp_optional(
            p1.cumulative_load,
            p2.cumulative_load,
            ratio
        )

        # -------------------------
        # Timestamp
        # -------------------------
        if p1.timestamp and p2.timestamp:

            diff = (
                p2.timestamp - p1.timestamp
            )

            result.time = (
                p1.timestamp
                +
                timedelta(
                    seconds=
                    diff.total_seconds() * ratio
                )
            )

        # -------------------------
        # Sensor
        # -------------------------
        result.sensor.heart_rate = (
            self._lerp_optional(
                p1.heart_rate,
                p2.heart_rate,
                ratio
            )
        )

        result.sensor.cadence = (
            self._lerp_optional(
                p1.cadence,
                p2.cadence,
                ratio
            )
        )

        result.sensor.speed = (
            self._lerp_optional(
                p1.speed,
                p2.speed,
                ratio
            )
        )

        # -------------------------
        # Feature
        # -------------------------
        result.feature.cumulative_load = (
            self._lerp_optional(
                p1.cumulative_load,
                p2.cumulative_load,
                ratio
            )
        )

        # -------------------------
        # Quality
        # -------------------------
        result.quality.is_measured = (
            ratio == 0.0 or ratio == 1.0
        )

        result.quality.interpolation_distance = (
            0.0
            if result.quality.is_measured
            else
            abs(
                (p2.distance or 0)
                -
                (p1.distance or 0)
            )
        )

        result.quality.interpolation_time = (
            0.0
            if result.quality.is_measured
            else
            (
                diff.total_seconds()
                if p1.timestamp and p2.timestamp
                else 0.0
            )
        )

        if result.quality.is_measured:
            result.quality.generation_score = 1.0
        else:
            result.quality.generation_score = 0.9
        result.quality.analysis_score = 1.0

        # -------------------------
        # Normalization info
        # -------------------------
        result.normalization.interpolated = (
            not result.quality.is_measured
        )

        result.normalization.ratio = ratio

        return result

    @staticmethod
    def _lerp(
        a: float,
        b: float,
        ratio: float
    ) -> float:
        return a + (b - a) * ratio

    @staticmethod
    def _lerp_optional(
        a,
        b,
        ratio
    ):
        if a is None or b is None:
            return None
        return a + (b - a) * ratio