# TRAnalyzer 開発仕様書 v1.0
## 1. プロジェクト概要
**目的**

GPXログから登山・トレイルランニングの活動を解析し、

- コース解析
- 疲労解析
- 負荷解析
- AI学習用データ生成
- SVG可視化
- CSV出力
- YouTubeコンテンツ生成支援

を行う。

## 2. 基本設計思想
データは3段階で管理する
```
GPX
 ↓
TrackPoint
 ↓
TrackAnalyzer
 ↓
TrackPoint(解析済)
 ↓
Normalizer
 ↓
NormalizedTrackPoint
 ↓
FeatureGenerator
 ↓
FatigueAnalyzer
 ↓
AI
```

## 3. TrackPoint と NormalizedTrackPoint の役割
**TrackPoint**

元データ＋解析結果
```
GPXに近いデータ
```
保持：
- 緯度経度
- 標高
- 時刻
- 心拍
- ケイデンス
- 距離
- 速度
- 勾配
- 累積負荷
- 疲労解析結果

___
**NormalizedTrackPoint**

AI解析用
一定間隔に正規化済みデータ
```
Geometry
Sensor
Feature
Quality
Flags
NormalizationInfo
```
で構成する。

## 4. 現在のクラス構成
**Track**
```
Track
```
保持：
```
metadata
points
```
___
**TrackMetadata**

保持：
```
name
file_name
start_time
end_time

total_distance
total_time

minimum_elevation
maximum_elevation

point_count

has_heart_rate
has_cadence
has_speed
```
___
**TrackPoint**
```
@dataclass
class TrackPoint
```

**GPX取得**
```
latitude
longitude

elevation
timestamp

heart_rate
cadence
```
___
**TrackAnalyzer計算**
```
distance
segment_distance

speed

slope

cumulative_load
```
___
**FatigueAnalyzer計算**
```
fatigue

hr_load
climb_load
speed_load
```

## 5. NormalizedTrackPoint
```
NormalizedTrackPoint
```

保持：
```
geometry
sensor
feature
quality
flags
normalization
```

## 6. Geometry
```
Geometry
```
保持：
```
latitude
longitude

elevation

distance
segment_distance

elapsed_time
```
___
***決定事項***

distance は保持する。

理由：
- SVG出力
- 距離軸グラフ
- AI特徴量
に必要。

## 7. Sensor

保持：
```
heart_rate

cadence

speed
```

## 8. Feature

現在：
```
slope

heading

curvature

climb_rate

descent_rate

load

cumulative_load
```
___
**意味**

load

区間負荷
```
前点→現在点
```
の
負荷
___
**cumulative_load**

累積負荷
```
スタート→現在点
```
の累積

## 9. Quality

現在設計
```
interpolation_distance

interpolation_time

generation_score

analysis_score

score

is_measured
```
___
**generation_score**

生成品質

Normalzierが設定

現在：
```
実測点     = 1.0
補間点     = 0.9
```
___
**analysis_score**

解析品質

将来AIが設定

現在：
```
1.0固定
```
___
**score**

```
generation_score
*
analysis_score
```
___
**決定事項**

scoreは保存値ではなく
```
@property
```
化する可能性あり。

現在は保留。

## 10. Flags

保持
```
is_stop

is_rest
```

## 11. NormalizationInfo

保持
```
index

source_index

ratio

interpolated
```
___
**source_index**

補間元インデックス

例
```
0m
5m
10m
15m
20m
```
なら
```
0
0
0
0
1
```
___
**ratio**

```
0.0～1.0
```

補間率

## 12. Interpolator

**実装済**

```
interpolate()
```
___ 
**補間対象**

Geometry
```
latitude
longitude
elevation
distance
```
___
Sensor
```
heart_rate
cadence
speed
```
___
Feature
```
cumulative_load
```
___
Quality
```
is_measured

interpolation_distance

interpolation_time

generation_score

analysis_score

score
```

## 13. Normalizer
方式
```
NormalizeMethod.DISTANCE

NormalizeMethod.LOAD
```

## 14. Distance方式

実装済
___
**動作**

例
```
0
20
```
↓
```
0
5
10
15
20
```
___
**実測点保持方式**

採用済
___
**テスト**

正常系

異常系

完了

## 15. Load方式

入力
```
TrackPoint.cumulative_load
```
___
出力
```
Feature.cumulative_load
```
___
**実装状況**

完了

- cumulative_load欠損検出
- cumulative_load逆転検出
- load_interval補間
- _find_load_segment

___
未完

Distance方式と同等の品質テスト群

## 16. Config
**Normalizer**

```
method

distance_interval

load_interval
```
___
現在値
```
distance_interval: 5.0
load_interval: 5.0
```
テストではfixtureで変更可

## 17. テスト状況
test_normalizer.py

現在
```
28 passed
```
___
Distance方式

完了

正常系
✓

異常系
✓

source_index
✓

ratio
✓

interval未満
✓

実測点保持
✓

Quality
✓
___
Load方式

完了

cumulative_load欠損
✓

cumulative_load逆転
✓

基本補間
✓

___
Load方式未実装テスト
実測点保持
未

source_index
未

ratio
未

interval未満
未

Quality
未

## 18. 今後の実装順序
**優先度1**

Load Normalizer完成

残テスト実装
___
**優先度2**

FeatureGenerator

実装開始
___
候補
```
heading

curvature

climb_rate

descent_rate

load
```
___
**優先度3**

FatigueAnalyzer

___
**優先度4**

AI品質評価

analysis_score導入
___
**優先度5**

CSV出力
___
**優先度6**

SVG生成

## 19. 決定事項
**Quality分離**

採用
```
generation_score

analysis_score
```
___
**実測点保持方式**

採用
___
**Geometryにdistance保持**

採用
___
**cumulative_load**

TrackPointにも保持

Featureにも保持

採用

___
**Interpolator一元管理**

採用

補間処理は全てInterpolatorで実施

## 20. 未決定事項
**AI品質評価式**

未決定
__
**load算出式**

未決定
__
**Feature追加候補**

未決定

候補
```
terrain_difficulty

altitude_effect

weather_effect
```

## 21. 懸念事項
**Feature肥大化**

Featureが増加する可能性

将来サブクラス化検討

___
**Quality肥大化**

AI導入後に項目増加予想

___
**FatigueAnalyzer**

現在仕様未確定部分あり

## 22. 現在の開発到達点
```
Config                100%
Track                 100%
TrackPoint            100%

Interpolator          100%

Normalizer Distance   100%

Normalizer Load       80%

FeatureGenerator       0%

FatigueAnalyzer       20%

SVG                   10%

CSV                   0%

AI                    0%
```
