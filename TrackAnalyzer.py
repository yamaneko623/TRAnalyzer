from typing import List
import math

from track.track_point import TrackPoint


class TrackAnalyzer:

    EARTH_RADIUS = 6371000.0   # m

    @classmethod
    def analyze(cls, points: List[TrackPoint]) -> None:

        if len(points) < 2:
            return

        # 先頭
        points[0].distance = 0.0
        points[0].segment_distance = 0.0
        points[0].speed = 0.0
        points[0].slope = 0.0

        total_distance = 0.0

        for i in range(1, len(points)):

            prev = points[i - 1]
            curr = points[i]

            # 区間距離
            segment = cls.calc_distance(
                prev.latitude,
                prev.longitude,
                curr.latitude,
                curr.longitude
            )

            curr.segment_distance = segment

            # 累積距離
            total_distance += segment
            curr.distance = total_distance

            # 速度
            curr.speed = cls.calc_speed(prev, curr, segment)

            # 勾配
            curr.slope = cls.calc_slope(prev, curr, segment)

    @classmethod
    def calc_distance(cls,
                    lat1,
                    lon1,
                    lat2,
                    lon2):

        lat1 = math.radians(lat1)
        lon1 = math.radians(lon1)

        lat2 = math.radians(lat2)
        lon2 = math.radians(lon2)

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = (
            math.sin(dlat / 2) ** 2
            + math.cos(lat1)
            * math.cos(lat2)
            * math.sin(dlon / 2) ** 2
        )

        c = 2 * math.atan2(
            math.sqrt(a),
            math.sqrt(1 - a)
        )

        return cls.EARTH_RADIUS * c

    @staticmethod
    def calc_speed(prev,
                curr,
                segment):

        if (
            prev.timestamp is None
            or curr.timestamp is None
        ):
            return None

        dt = (
            curr.timestamp -
            prev.timestamp
        ).total_seconds()

        if dt <= 0:
            return 0

        return segment / dt
    
    @staticmethod
    def calc_slope(prev,
                curr,
                segment):

        if (
            prev.elevation is None
            or curr.elevation is None
        ):
            return None

        if segment <= 0:
            return 0

        return (
            curr.elevation -
            prev.elevation
        ) / segment