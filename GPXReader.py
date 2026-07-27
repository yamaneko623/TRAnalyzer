from datetime import datetime
from track.track_point import TrackPoint
from pathlib import Path
import gpxpy
from typing import List

# def parse_track_point(trkpt, ns):

#     # 必須
#     lat = float(trkpt.attrib["lat"])
#     lon = float(trkpt.attrib["lon"])


#     # 標高
#     ele = trkpt.find("ele")

#     elevation = (
#         float(ele.text)
#         if ele is not None
#         else None
#     )


#     # 時刻
#     time = trkpt.find("time")

#     timestamp = None

#     if time is not None:
#         timestamp = datetime.fromisoformat(
#             time.text.replace("Z","+00:00")
#         )


#     # extensions
#     hr = None
#     distance = None
#     cadence = None
#     speed = None

#     ext = trkpt.find("extensions")

#     if ext is not None:
#         hr_node = ext.find(
#             ".//{*}hr"
#         )

#         if hr_node is not None:
#             hr = int(hr_node.text)


#         dist_node = ext.find(
#             ".//{*}distance"
#         )

#         if dist_node is not None:
#             distance = float(dist_node.text)


#         cad_node = ext.find(
#             ".//{*}cadence"
#         )

#         if cad_node is not None:
#             cadence = int(cad_node.text)


#         speed_node = ext.find(
#             ".//{*}speed"
#         )

#         if speed_node is not None:
#             speed = float(speed_node.text)

#     return TrackPoint(
#         latitude=lat,
#         longitude=lon,
#         elevation=elevation,
#         timestamp=timestamp,
#         heart_rate=hr,
#         distance=distance,
#         cadence=cadence,
#         speed=speed
#     )

class GPXReader:
    @staticmethod
    def load(path: Path) -> List[TrackPoint]:
        # =========================
        # GPX 読み込み
        # =========================
        with path.open(encoding="utf-8") as f:
            gpx = gpxpy.parse(f)
        
        points = [] 

        for p in gpx.tracks[0].segments[0].points:
            hr = None
            distance = None
            cadence = None
            speed = None

            # =========================
            # extensions取得
            # =========================
            for ext in p.extensions:

                # ext.tag は namespace付きになる場合がある
                tag = ext.tag.split("}")[-1]


                if tag == "hr":
                    hr = int(ext.text)

                # elif tag == "distance":
                #     distance = float(ext.text)

                elif tag == "cadence":
                    cadence = int(ext.text)

                # elif tag == "speed":
                #     speed = float(ext.text)

            # =========================
            # TrackPoint生成
            # =========================
            points.append(
                TrackPoint(
                    timestamp=p.time,
                    latitude=p.latitude,
                    longitude=p.longitude,
                    elevation=p.elevation,
                    heart_rate=hr,
                    cadence=cadence
                )
            )
        return points                    
