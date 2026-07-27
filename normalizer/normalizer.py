"""
normalizer.py

TrackPoint列を一定基準で正規化し、
NormalizedTrackを生成する。

正規化方式:
    - distance
    - load
"""
from typing import List

from config.config import Config
from config.config_enum import NormalizeMethod

from track.track import Track, NormalizedTrack
from track.normalized_track_point import NormalizedTrackPoint
from track.track_point import TrackPoint

from .interpolator import Interpolator

class Normalizer:
    """
    TrackをNormalizedTrackへ変換するクラス

    Parameters
    ----------
    config : Config
        設定情報

    interpolator : Interpolator
        補間処理クラス
    """
    def __init__( self, config: Config, interpolator: Interpolator ):
        """
        初期化

        Parameters
        ----------
        config:
            設定

        interpolator:
            補間処理クラス
        """
        self.config = config
        self.interpolator = interpolator

    # ==================================================
    # Public
    # ==================================================
    def normalize( self, track: Track ) -> NormalizedTrack:
        """
        Trackを正規化する

        Parameters
        ----------
        track : Track
            元GPXトラック

        Returns
        -------
        NormalizedTrack
            正規化済みトラック
        """
        if track is None:
            raise ValueError("track must not be None")

        method = self.config.normalizer.method
        if method == NormalizeMethod.DISTANCE:
            self._validate_distance(track.points)
            points = self._normalize_distance(track.points)
        elif method == NormalizeMethod.LOAD:
            points = self._normalize_load(track.points)
        else:
            raise ValueError(f"Unknown normalize method: {method}")

        return NormalizedTrack(
            metadata=track.metadata,
            points=points
        )

    def _set_normalization_info(
        self,
        point: NormalizedTrackPoint,
        *,
        index: int = 0,
        source_index: int = 0,
        ratio: float = 0.0,
    ) -> None:
        """
        正規化情報を設定する。
        """
        point.normalization.index = index
        point.normalization.source_index = source_index
        point.normalization.ratio = ratio

    def _append_normalized_point(
        self,
        normalized_points: List[NormalizedTrackPoint],
        points: List[TrackPoint],
        p1: TrackPoint,
        p2: TrackPoint,
        ratio: float,
    ) -> None:
        """
        補間点を生成し、正規化情報を設定して追加する。
        """
        point = self.interpolator.interpolate(
            p1,
            p2,
            ratio
        )

        if ratio == 1.0:
            source_index = points.index(p2)
            normalization_ratio = 0.0
        else:
            source_index = points.index(p1)
            normalization_ratio = ratio

        self._set_normalization_info(
            point,
            index=len(normalized_points),
            source_index=source_index,
            ratio=normalization_ratio,
        )

        normalized_points.append(point)

    def _append_final_measured_point(
        self,
        normalized_points: List[NormalizedTrackPoint],
        points: List[TrackPoint],
    ) -> None:
        """
        最終実測点を正規化結果へ追加する。
        """
        point = self.interpolator.interpolate(
            points[-2],
            points[-1],
            1.0
        )

        self._set_normalization_info(
            point,
            index=len(normalized_points),
            source_index=len(points) - 1,
            ratio=0.0,
        )

        normalized_points.append(point)

    def _create_single_normalized_point(
        self,
        point: TrackPoint,
    ) -> NormalizedTrackPoint:
        """
        1点のみのトラックを実測点として正規化する。
        """
        normalized_point = (
            self.interpolator.interpolate(
                point,
                point,
                0.0,
            )
        )

        self._set_normalization_info(
            normalized_point,
            index=0,
            source_index=0,
            ratio=0.0,
        )

        return normalized_point

    # ==================================================
    # Distance normalization
    # ==================================================
    def _normalize_distance( self, points ):
        """
        距離一定間隔で正規化する

        Parameters
        ----------
        points : list[TrackPoint]

        Returns
        -------
        list[NormalizedTrackPoint]
        """
        normalized_points = []
        if len(points) == 0:
            return normalized_points

        # 1点のみの場合
        # 実測点として保持
        if len(points) == 1:
            return [
                self._create_single_normalized_point(
                    points[0]
                )            
            ]
            
        interval = (
            self.config.normalizer.distance_interval
        )

        total_distance = points[-1].distance
        target_distance = 0.0

        while target_distance <= total_distance:
            p1, p2 = self._find_segment(
                points,
                target_distance
            )

            if p1 is None or p2 is None:
                break

            segment = (
                p2.distance -
                p1.distance
            )

            ratio = self._calculate_ratio(
                p1.distance,
                p2.distance,
                target_distance,
            )

            self._append_normalized_point(
                normalized_points,
                points,
                p1,
                p2,
                ratio,
            )

            target_distance += interval

        # 最終実測点が未追加の場合は追加
        last = normalized_points[-1]
        if last.geometry.distance != total_distance:
            self._append_final_measured_point(
                normalized_points,
                points
            )

        return normalized_points

    def _validate_cumulative_load(
        self,
        points: list[TrackPoint],
    ) -> None:
        """
        cumulative_loadの妥当性を確認する。
        """
        for point in points:
            if point.cumulative_load is None:
                raise ValueError(
                    "cumulative_load is required"
                )

        for current, next_point in zip(
            points,
            points[1:],
            strict=False,
        ):
            if (
                next_point.cumulative_load
                < current.cumulative_load
            ):
                raise ValueError(
                    "cumulative_load must be increasing"
                )

    def _calculate_ratio(
        self,
        start: float,
        end: float,
        target: float,
    ) -> float:
        """
        区間内の補間比率を計算する。
        """
        segment = end - start

        if segment == 0:
            return 0.0

        return (
            target - start
        ) / segment

    # ==================================================
    # Load normalization
    # ==================================================
    def _normalize_load( self, points: List[TrackPoint] ) -> List[NormalizedTrackPoint]:
        """
        負荷一定間隔で正規化
        """
        normalized_points = []

        if len(points) == 0:
            return normalized_points

        # cumulative_load未設定確認
        self._validate_cumulative_load(points)

        # 1点のみの場合
        # 実測点として保持
        if len(points) == 1:
            return [
                self._create_single_normalized_point(
                    points[0]
                )            
            ]

        interval = self.config.normalizer.load_interval
        total_load = points[-1].cumulative_load

        target_load = 0.0

        while target_load <= total_load:
            p1, p2 = self._find_load_segment(
                points,
                target_load
            )

            if p1 is None or p2 is None:
                break

            segment = (
                p2.cumulative_load
                -
                p1.cumulative_load
            )

            ratio = self._calculate_ratio(
                p1.cumulative_load,
                p2.cumulative_load,
                target_load,
            )

            point = self.interpolator.interpolate(
                p1,
                p2,
                ratio
            )

            self._append_normalized_point(
                normalized_points,
                points,
                p1,
                p2,
                ratio,
            )            
            target_load += interval

        # 最終実測点が未追加の場合は追加
        last = normalized_points[-1]

        if (
            last.feature.cumulative_load
            !=
            total_load
        ):
            self._append_final_measured_point(
                normalized_points,
                points
            )

        return normalized_points

    def _find_load_segment(
        self,
        points: List[TrackPoint],
        target_load: float
    ):
        """
        cumulative_load上の補間区間を探す
        """
        for i in range(len(points)-1):
            p1 = points[i]
            p2 = points[i+1]

            if (
                p1.cumulative_load
                <= target_load
                <=
                p2.cumulative_load
            ):
                return p1, p2

        return None, None

    def _find_segment( self, points, target_distance: float ):
        """
        指定距離を含むTrackPoint間を検索する

        Parameters
        ----------
        points : list[TrackPoint]
            元TrackPoint列

        target_distance : float
            正規化対象距離[m]

        Returns
        -------
        tuple[TrackPoint, TrackPoint] | tuple[None, None]
            補間対象となる前後のTrackPoint
        """
        for i in range(len(points) - 1):
            p1 = points[i]
            p2 = points[i + 1]

            if (
                p1.distance <= target_distance
                <= p2.distance
            ):
                return p1, p2

        return None, None
    
    def _validate_distance( self, points ):
        """
        累積距離の妥当性確認
        """
        previous = -1
        for point in points:
            if point.distance is None:
                raise ValueError("distance is None")

            if point.distance < previous:
                raise ValueError("distance is not monotonic")

            previous = point.distance
