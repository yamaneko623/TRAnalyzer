from typing import List

from track.track_point import TrackPoint


class FatigueAnalyzer:
    """
    TrackPointから疲労度を計算する

    入力:
        TrackAnalyzer済みのTrackPoint

    出力:
        TrackPointへ以下を設定

        fatigue
        hr_load
        climb_load
        speed_load
    """


    def __init__(
        self,
        resting_hr=45,
        max_hr=180
    ):

        self.resting_hr = resting_hr
        self.max_hr = max_hr



    def analyze(
        self,
        points: List[TrackPoint]
    ) -> None:


        if len(points) == 0:
            return


        base_speed = self._calc_base_speed(points)

        cumulative = 0.0


        for i, point in enumerate(points):


            # ------------------------
            # 初期点
            # ------------------------

            if i == 0:

                point.fatigue = 0.0
                point.hr_load = 0.0
                point.climb_load = 0.0
                point.speed_load = 0.0

                continue



            prev = points[i - 1]



            # ------------------------
            # 経過時間
            # ------------------------

            dt = 1.0


            if (
                point.timestamp is not None
                and prev.timestamp is not None
            ):

                dt = (
                    point.timestamp -
                    prev.timestamp
                ).total_seconds()


            if dt <= 0:
                dt = 1.0



            # ------------------------
            # 各負荷計算
            # ------------------------

            hr_load = self._calc_hr_load(
                point.heart_rate
            )


            climb_load = self._calc_climb_load(
                prev,
                point
            )


            speed_load = self._calc_speed_load(
                point.speed,
                base_speed
            )



            # ------------------------
            # 瞬間負荷
            # ------------------------

            instant = (

                hr_load * 0.5 +

                climb_load * 0.3 +

                speed_load * 0.2

            )



            # ------------------------
            # 累積疲労
            # ------------------------

            cumulative += (
                instant *
                dt /
                7200
            )


            fatigue = min(
                cumulative * 100,
                100
            )



            # ------------------------
            # TrackPointへ保存
            # ------------------------

            point.hr_load = hr_load

            point.climb_load = climb_load

            point.speed_load = speed_load

            point.fatigue = fatigue



    # ==================================================
    # 心拍負荷
    # ==================================================

    def _calc_hr_load(
        self,
        hr
    ):

        if hr is None:
            return 0.0


        value = (

            hr -
            self.resting_hr

        ) / (

            self.max_hr -
            self.resting_hr

        )


        return max(
            0.0,
            min(value, 1.0)
        )



    # ==================================================
    # 登坂負荷
    # ==================================================

    def _calc_climb_load(
        self,
        prev,
        current
    ):


        if (
            prev.elevation is None
            or current.elevation is None
            or prev.distance is None
            or current.distance is None
        ):
            return 0.0



        dh = (
            current.elevation -
            prev.elevation
        )


        dd = (
            current.distance -
            prev.distance
        )


        if dd <= 0:
            return 0.0



        slope = dh / dd



        # 下りは現在考慮しない
        if slope <= 0:
            return 0.0



        # 10%勾配で最大負荷
        return min(
            slope * 10,
            1.0
        )



    # ==================================================
    # 速度低下負荷
    # ==================================================

    def _calc_speed_load(
        self,
        speed,
        base_speed
    ):


        if (
            speed is None
            or base_speed <= 0
        ):
            return 0.0



        drop = (
            1 -
            speed /
            base_speed
        )


        return max(
            0.0,
            min(drop, 1.0)
        )



    # ==================================================
    # 基準速度
    # ==================================================

    def _calc_base_speed(
        self,
        points
    ):


        speeds = []


        # 最初の300点を基準
        for p in points:

            if p.speed is not None:

                speeds.append(
                    p.speed
                )


            if len(speeds) >= 300:
                break



        if len(speeds) == 0:
            return 0.0



        return (
            sum(speeds) /
            len(speeds)
        )