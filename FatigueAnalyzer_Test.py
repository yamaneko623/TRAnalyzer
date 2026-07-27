from fatigue_analyzer import FatigueAnalyzer
from GPXReader import GPXReader
from pathlib import Path
from TrackAnalyzer import TrackAnalyzer
from config.config import Config


gpx_file ="U:/logs/トレラン・登山/トレラン/2026/20260601_浅間山/GPX/COROS/嬬恋村_トレイルラン20260601065147.gpx"

cfg = Config.load("config/config.yaml")
# print(f"resting_hr:{cfg.fatigue.resting_hr}\nmax_hr:{cfg.fatigue.max_hr}")
# print(f"cfg: \n {cfg}")
# print(repr(cfg.output.save_normalized_track))
# print(type(cfg.output.save_normalized_track))

points = GPXReader.load(Path(gpx_file))

TrackAnalyzer.analyze(points)

analyzer = FatigueAnalyzer(
    resting_hr=cfg.fatigue.resting_hr,
    max_hr=cfg.fatigue.max_hr
)


results = analyzer.analyze(points)

for p in points:
    print(
        p.distance,
        p.elevation,
        p.heart_rate,
        p.fatigue
    )