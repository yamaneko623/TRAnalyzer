from dataclasses import dataclass


@dataclass
class Quality:
    """
    データ品質

    Attributes
    ----------
    interpolation_distance : float
        実測点から補間距離 [m]

    interpolation_time : float
        実測点から補間時間 [sec]

    generation_score : float
        データ生成品質 (Normalizerが付与)

    analysis_score : float
        解析品質
        FeatureGeneratorやAIが更新する品質

    score : float
        総合品質
        generation_score × analysis_score

    is_measured : bool
        実測点ならTrue
    """
    interpolation_distance: float = 0.0
    interpolation_time: float = 0.0

    generation_score: float = 1.0
    analysis_score: float = 1.0

    is_measured: bool = True
    
    @property
    def score(self) -> float:
        return (
            self.generation_score *
            self.analysis_score
        )