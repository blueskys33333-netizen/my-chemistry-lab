
"""
MY CHEMISTRY LAB
Oxidation Reduction Engine

산화·환원 반응의 산화수 변화와 전자 이동을 분석한다.

주의:
- 일반적인 무기 화합물의 산화수 규칙을 교육용으로 구현한다.
- 복잡한 배위 화합물, 유기 반응, 공명 구조 등은
  자동으로 완벽하게 분석하지 않는다.
- 완전한 화학 반응식 자동 균형화는 별도 기능이다.
"""

from dataclasses import dataclass, asdict
from typing import Dict, List, Optional
import re
import math


@dataclass
class OxidationChange:
    element: str
    initial_number: float
    final_number: float
    atom_count: int = 1

    def validate(self):
        if not self.element:
            raise ValueError("원소 기호가 필요합니다.")

        if not all(math.isfinite(v) for v in [
            self.initial_number,
            self.final_number
        ]):
            raise ValueError("산화수는 유한한 숫자여야 합니다.")

        if self.atom_count <= 0:
            raise ValueError("원자 수는 양수여야 합니다.")


@dataclass
class RedoxAnalysis:
    changes: List[OxidationChange]

    def validate(self):
        if not self.changes:
            raise ValueError("산화수 변화 정보가 필요합니다.")

        for change in self.changes:
            change.validate()


class OxidationReductionEngine:

    OXIDATION_RULES = {
        "alkali_metals": 1,
        "alkaline_earth_metals": 2
    }

    def __init__(self):
        self.analysis_history = []

    def classify_change(
        self,
        initial_number: float,
        final_number: float
    ) -> str:
        """산화수 변화에 따른 산화·환원 판정."""

        if not all(math.isfinite(v) for v in [
            initial_number,
            final_number
        ]):
            raise ValueError("산화수는 유한한 숫자여야 합니다.")

        if final_number > initial_number:
            return "oxidation"

        if final_number < initial_number:
            return "reduction"

        return "no_change"

    def calculate_electron_change(
        self,
        initial_number: float,
        final_number: float,
        atom_count: int = 1
    ) -> float:
        """
        원자 하나당 산화수 변화에 원자 수를 곱한다.

        양수: 산화에 해당하는 전자 방출량
        음수: 환원에 해당하는 전자 수용량
        """

        if atom_count <= 0:
            raise ValueError("원자 수는 양수여야 합니다.")

        return (
            final_number - initial_number
        ) * atom_count

    def analyze_change(
        self,
        change: OxidationChange
    ) -> Dict:

        change.validate()

        difference = (
            change.final_number
            - change.initial_number
        )

        classification = self.classify_change(
            change.initial_number,
            change.final_number
        )

        return {
            "element": change.element,
            "initial_oxidation_number":
                change.initial_number,
            "final_oxidation_number":
                change.final_number,
            "change_per_atom": difference,
            "atom_count": change.atom_count,
            "total_electron_change": (
                difference * change.atom_count
            ),
            "classification": classification
        }

    def analyze_reaction(
        self,
        changes: List[OxidationChange]
    ) -> Dict:
        """여러 원소의 산화수 변화를 함께 분석한다."""

        analysis = RedoxAnalysis(changes)
        analysis.validate()

        results = [
            self.analyze_change(change)
            for change in changes
        ]

        oxidation_total = sum(
            item["total_electron_change"]
            for item in results
            if item["classification"] == "oxidation"
        )

        reduction_total = sum(
            abs(item["total_electron_change"])
            for item in results
            if item["classification"] == "reduction"
        )

        has_oxidation = oxidation_total > 0
        has_reduction = reduction_total > 0

        if has_oxidation and has_reduction:
            reaction_type = "redox"
        elif has_oxidation:
            reaction_type = "oxidation_only"
        elif has_reduction:
            reaction_type = "reduction_only"
        else:
            reaction_type = "no_redox_change"

        electron_balanced = math.isclose(
            oxidation_total,
            reduction_total,
            rel_tol=1e-9,
            abs_tol=1e-9
        )

        report = {
            "reaction_type": reaction_type,
            "element_changes": results,
            "electrons_released": oxidation_total,
            "electrons_accepted": reduction_total,
            "electron_balance": electron_balanced
        }

        self.analysis_history.append(report)

        return report

    def identify_oxidizing_and_reducing_agents(
        self,
        changes: List[OxidationChange]
    ) -> Dict:
        """
        산화제와 환원제의 개념적 분류.

        환원되는 물질: 산화제
        산화되는 물질: 환원제
        """

        oxidation_agents = []
        reducing_agents = []

        for change in changes:
            result = self.analyze_change(change)

            if result["classification"] == "reduction":
                oxidation_agents.append(change.element)

            elif result["classification"] == "oxidation":
                reducing_agents.append(change.element)

        return {
            "oxidizing_agents": oxidation_agents,
            "reducing_agents": reducing_agents
        }

    def check_electron_balance(
        self,
        electrons_released: float,
        electrons_accepted: float,
        tolerance: float = 1e-9
    ) -> Dict:

        values = [
            electrons_released,
            electrons_accepted,
            tolerance
        ]

        if not all(math.isfinite(v) for v in values):
            raise ValueError("입력값이 올바르지 않습니다.")

        if electrons_released < 0 or electrons_accepted < 0:
            raise ValueError("전자량은 음수일 수 없습니다.")

        if tolerance < 0:
            raise ValueError("허용 오차는 0 이상이어야 합니다.")

        difference = abs(
            electrons_released - electrons_accepted
        )

        return {
            "released": electrons_released,
            "accepted": electrons_accepted,
            "difference": difference,
            "balanced": difference <= tolerance
        }

    def calculate_oxidation_number_from_sum(
        self,
        total_charge: float,
        known_oxidation_sum: float,
        atom_count: int = 1
    ) -> float:
        """
        산화수 합 규칙을 이용한 미지 산화수 계산.

        x*n + known_sum = total_charge
        """

        if atom_count <= 0:
            raise ValueError("원자 수는 양수여야 합니다.")

        if not all(math.isfinite(v) for v in [
            total_charge,
            known_oxidation_sum
        ]):
            raise ValueError("입력값이 올바르지 않습니다.")

        return (
            total_charge - known_oxidation_sum
        ) / atom_count

    def get_common_oxidation_number(
        self,
        element: str,
        compound_context: Optional[str] = None
    ) -> Optional[float]:
        """
        자주 쓰이는 산화수 규칙의 기본값을 제공한다.

        예외가 많으므로 확정값이 아니라 참고값이다.
        """

        fixed_values = {
            "Li": 1,
            "Na": 1,
            "K": 1,
            "Mg": 2,
            "Ca": 2,
            "Al": 3,
            "F": -1
        }

        if element in fixed_values:
            return float(fixed_values[element])

        if element == "O":
            if compound_context == "peroxide":
                return -1.0

            return -2.0

        if element == "H":
            if compound_context == "metal_hydride":
                return -1.0

            return 1.0

        if element == "Cl":
            return -1.0

        return None

    def check_half_reaction_charge(
        self,
        left_charge: float,
        right_charge: float,
        electrons: int = 0
    ) -> Dict:
        """
        반쪽 반응의 전하 균형을 확인한다.

        electrons는 오른쪽으로 이동하는 전자 수로 정의한다.
        따라서 오른쪽 전하에 -electrons를 반영한다.
        """

        if electrons < 0:
            raise ValueError("전자 수는 0 이상이어야 합니다.")

        if not all(math.isfinite(v) for v in [
            left_charge,
            right_charge
        ]):
            raise ValueError("전하 입력값이 올바르지 않습니다.")

        adjusted_right = right_charge - electrons

        return {
            "left_charge": left_charge,
            "right_charge": right_charge,
            "electrons_on_right": electrons,
            "adjusted_right_charge": adjusted_right,
            "balanced": math.isclose(
                left_charge,
                adjusted_right,
                abs_tol=1e-9
            )
        }

    def get_history(self) -> List[Dict]:
        return list(self.analysis_history)

    def clear_history(self):
        self.analysis_history.clear()


def create_oxidation_reduction_engine():
    return OxidationReductionEngine()


def create_example_redox_reaction():
    """
    교육용 산화·환원 예시.

    Zn -> Zn2+ + 2e-
    Cu2+ + 2e- -> Cu

    아연은 산화되고 구리는 환원된다.
    """

    engine = create_oxidation_reduction_engine()

    changes = [
        OxidationChange(
            element="Zn",
            initial_number=0,
            final_number=2,
            atom_count=1
        ),
        OxidationChange(
            element="Cu",
            initial_number=2,
            final_number=0,
            atom_count=1
        )
    ]

    return engine.analyze_reaction(changes)
