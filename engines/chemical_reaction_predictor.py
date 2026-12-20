
"""
MY CHEMISTRY LAB
Chemical Reaction Predictor

교육용 화학 반응 가능성 분석 엔진

기능:
- 반응 유형 분류
- 반응 조건 분석
- 산-염기 반응 분석
- 침전 반응 분석
- 연소 반응 조건 분석
- 산화-환원 가능성 분석
- 반응 가능성 평가
- 반응 예측 기록
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
import math


@dataclass
class ReactionPrediction:
    reaction_type: str
    possibility: str
    confidence: float
    conditions: Dict
    explanation: str
    limitations: str

    def to_dict(self) -> Dict:
        return {
            "reaction_type": self.reaction_type,
            "possibility": self.possibility,
            "confidence": self.confidence,
            "conditions": self.conditions,
            "explanation": self.explanation,
            "limitations": self.limitations
        }


class ChemicalReactionPredictor:
    """
    화학 반응의 유형과 조건을 교육용 규칙으로 분석한다.

    이 엔진은 임의의 두 물질 사이에서 실제 반응식을
    자동 생성하거나 반응을 확정하지 않는다.
    """

    LIMITATIONS = (
        "교육용 규칙 기반 예측입니다. 실제 반응 여부와 생성물은 "
        "농도, 용매, 온도, 압력, 촉매, 반응 속도 및 "
        "열역학적 조건에 따라 달라집니다."
    )

    def __init__(self):
        self.predictions: List[ReactionPrediction] = []

    @staticmethod
    def _finite(value, name: str) -> float:
        value = float(value)

        if not math.isfinite(value):
            raise ValueError(f"{name}은 유한한 숫자여야 합니다.")

        return value

    @staticmethod
    def _positive(value, name: str) -> float:
        value = float(value)

        if not math.isfinite(value) or value <= 0:
            raise ValueError(
                f"{name}은 0보다 큰 유한한 값이어야 합니다."
            )

        return value

    def _record(
        self,
        reaction_type: str,
        possibility: str,
        confidence: float,
        conditions: Dict,
        explanation: str
    ) -> ReactionPrediction:

        prediction = ReactionPrediction(
            reaction_type=reaction_type,
            possibility=possibility,
            confidence=max(0.0, min(1.0, confidence)),
            conditions=conditions,
            explanation=explanation,
            limitations=self.LIMITATIONS
        )

        self.predictions.append(prediction)
        return prediction

    def analyze_temperature(
        self,
        temperature_k: float,
        minimum_k: float,
        maximum_k: float
    ) -> Dict:
        """입력 온도가 지정한 범위에 있는지 확인한다."""

        temperature = self._finite(
            temperature_k, "온도"
        )
        minimum = self._finite(
            minimum_k, "최저 온도"
        )
        maximum = self._finite(
            maximum_k, "최고 온도"
        )

        if temperature < 0 or minimum < 0 or maximum < minimum:
            raise ValueError("온도 범위가 올바르지 않습니다.")

        return {
            "temperature_k": temperature,
            "within_range": minimum <= temperature <= maximum,
            "minimum_k": minimum,
            "maximum_k": maximum
        }

    def analyze_acid_base(
        self,
        acid_present: bool,
        base_present: bool,
        acid_ph: Optional[float] = None,
        base_ph: Optional[float] = None
    ) -> ReactionPrediction:
        """산과 염기가 함께 존재하는지 분석한다."""

        conditions = {
            "acid_present": bool(acid_present),
            "base_present": bool(base_present),
            "acid_ph": acid_ph,
            "base_ph": base_ph
        }

        if acid_ph is not None:
            acid_ph = self._finite(acid_ph, "산의 pH")

        if base_ph is not None:
            base_ph = self._finite(base_ph, "염기의 pH")

        if acid_ph is not None and not 0 <= acid_ph <= 14:
            raise ValueError("pH는 0~14 범위로 입력해야 합니다.")

        if base_ph is not None and not 0 <= base_ph <= 14:
            raise ValueError("pH는 0~14 범위로 입력해야 합니다.")

        if acid_present and base_present:
            return self._record(
                "산-염기 반응",
                "반응 가능성 있음",
                0.85,
                conditions,
                "산과 염기가 함께 존재하므로 중화 반응 가능성이 있습니다."
            )

        return self._record(
            "산-염기 반응",
            "판단 근거 부족",
            0.2,
            conditions,
            "산과 염기가 모두 확인되지 않았습니다."
        )

    def analyze_precipitation(
        self,
        cation: str,
        anion: str,
        solubility_product: Optional[float] = None,
        ion_product: Optional[float] = None
    ) -> ReactionPrediction:
        """
        침전 생성 가능성을 분석한다.

        Q와 Ksp가 모두 주어지면 Q > Ksp인지 비교한다.
        """

        if not cation or not anion:
            raise ValueError("양이온과 음이온을 입력해야 합니다.")

        conditions = {
            "cation": cation,
            "anion": anion,
            "Ksp": solubility_product,
            "Q": ion_product
        }

        if solubility_product is None or ion_product is None:
            return self._record(
                "침전 반응",
                "판단 근거 부족",
                0.2,
                conditions,
                "이온곱 Q와 용해도곱 Ksp가 모두 필요합니다."
            )

        ksp = self._positive(
            solubility_product, "Ksp"
        )
        q = self._finite(
            ion_product, "이온곱"
        )

        if q < 0:
            raise ValueError("이온곱은 음수일 수 없습니다.")

        conditions["Ksp"] = ksp
        conditions["Q"] = q

        if q > ksp:
            return self._record(
                "침전 반응",
                "침전 생성 가능",
                0.95,
                conditions,
                "이온곱 Q가 용해도곱 Ksp보다 큽니다."
            )

        if math.isclose(q, ksp, rel_tol=1e-9):
            return self._record(
                "침전 반응",
                "포화 평형 상태",
                0.9,
                conditions,
                "이온곱과 용해도곱이 거의 같습니다."
            )

        return self._record(
            "침전 반응",
            "침전 생성 조건 미충족",
            0.95,
            conditions,
            "이온곱 Q가 용해도곱 Ksp보다 작습니다."
        )

    def analyze_combustion_conditions(
        self,
        fuel_present: bool,
        oxygen_present: bool,
        ignition_temperature_reached: bool
    ) -> ReactionPrediction:
        """연소의 기본적인 필요 조건을 확인한다."""

        conditions = {
            "fuel_present": bool(fuel_present),
            "oxygen_present": bool(oxygen_present),
            "ignition_temperature_reached": bool(
                ignition_temperature_reached
            )
        }

        ready = (
            fuel_present
            and oxygen_present
            and ignition_temperature_reached
        )

        if ready:
            return self._record(
                "연소",
                "연소 조건이 충족될 수 있음",
                0.8,
                conditions,
                "연료, 산소, 점화 조건이 모두 존재합니다. "
                "실제 연소 여부는 물질과 환경에 따라 달라집니다."
            )

        return self._record(
            "연소",
            "필요 조건 미충족",
            0.95,
            conditions,
            "연소의 기본 조건 중 하나 이상이 확인되지 않았습니다."
        )

    def analyze_redox(
        self,
        oxidation_number_before: float,
        oxidation_number_after: float
    ) -> ReactionPrediction:
        """산화수 변화로 산화 또는 환원 여부를 분류한다."""

        before = self._finite(
            oxidation_number_before, "반응 전 산화수"
        )
        after = self._finite(
            oxidation_number_after, "반응 후 산화수"
        )

        conditions = {
            "oxidation_number_before": before,
            "oxidation_number_after": after,
            "change": after - before
        }

        change = after - before

        if change > 0:
            return self._record(
                "산화",
                "산화 확인",
                0.95,
                conditions,
                "산화수가 증가했습니다."
            )

        if change < 0:
            return self._record(
                "환원",
                "환원 확인",
                0.95,
                conditions,
                "산화수가 감소했습니다."
            )

        return self._record(
            "산화-환원",
            "산화수 변화 없음",
            0.95,
            conditions,
            "입력된 산화수의 변화가 없습니다."
        )

    def analyze_combination(
        self,
        reactants: List[str]
    ) -> ReactionPrediction:
        """반응물 개수를 바탕으로 조합 유형을 분류한다."""

        if not isinstance(reactants, list):
            raise TypeError("반응물은 리스트로 입력해야 합니다.")

        cleaned = [
            str(item).strip()
            for item in reactants
            if str(item).strip()
        ]

        if len(cleaned) < 2:
            return self._record(
                "반응 조합",
                "판단 근거 부족",
                0.1,
                {"reactants": cleaned},
                "두 개 이상의 반응물이 필요합니다."
            )

        return self._record(
            "반응 조합",
            "추가 분석 필요",
            0.3,
            {"reactants": cleaned},
            "반응물 목록만으로는 생성물이나 실제 반응 여부를 "
            "확정할 수 없습니다."
        )

    def analyze_reaction_conditions(
        self,
        temperature_k: float,
        pressure_pa: float,
        catalyst_present: bool = False
    ) -> Dict:
        """반응 조건을 정리한다. 반응 여부를 확정하지는 않는다."""

        temperature = self._positive(
            temperature_k, "온도"
        )
        pressure = self._positive(
            pressure_pa, "압력"
        )

        return {
            "temperature_k": temperature,
            "pressure_pa": pressure,
            "catalyst_present": bool(catalyst_present),
            "note": (
                "조건 정보만으로 반응의 자발성이나 속도를 "
                "확정할 수 없습니다."
            )
        }

    def get_predictions(self) -> List[Dict]:
        """저장된 예측 목록을 반환한다."""

        return [
            prediction.to_dict()
            for prediction in self.predictions
        ]

    def get_summary(self) -> Dict:
        """예측 결과 요약."""

        counts = {}

        for prediction in self.predictions:
            key = prediction.reaction_type
            counts[key] = counts.get(key, 0) + 1

        return {
            "prediction_count": len(self.predictions),
            "reaction_type_counts": counts
        }

    def clear(self):
        """예측 기록 초기화."""

        self.predictions.clear()


def create_chemical_reaction_predictor():
    """반응 예측 엔진 생성."""

    return ChemicalReactionPredictor()
