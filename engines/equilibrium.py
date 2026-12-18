
"""
MY CHEMISTRY LAB
Chemical Equilibrium Engine

교육용 화학 평형 계산 엔진
- 반응지수 Q 계산
- 평형상수 K 계산 및 저장
- 반응 진행 방향 예측
- 간단한 가역반응 평형 농도 계산
- 르샤틀리에 원리의 정성적 설명

주의:
이 모델은 이상적인 묽은 용액과 일정한 온도를 가정한다.
실제 활동도, 복잡한 반응 메커니즘, 온도에 따른 K 변화는
별도 모델이 필요하다.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
import math


@dataclass
class EquilibriumReaction:
    name: str
    reactants: Dict[str, float]
    products: Dict[str, float]
    equilibrium_constant: float
    description: str = ""


class EquilibriumEngine:

    def __init__(self):
        self.reactions: Dict[str, EquilibriumReaction] = {}
        self.register_default_reactions()

    # ---------------------------------
    # 반응 등록
    # ---------------------------------

    def register_reaction(
        self,
        name: str,
        reactants: Dict[str, float],
        products: Dict[str, float],
        equilibrium_constant: float,
        description: str = ""
    ):

        if equilibrium_constant <= 0:
            raise ValueError("평형상수 K는 0보다 커야 합니다.")

        if not reactants or not products:
            raise ValueError("반응물과 생성물이 모두 필요합니다.")

        for coefficient in list(reactants.values()) + list(products.values()):
            if coefficient <= 0:
                raise ValueError("반응 계수는 0보다 커야 합니다.")

        self.reactions[name] = EquilibriumReaction(
            name=name,
            reactants=reactants.copy(),
            products=products.copy(),
            equilibrium_constant=equilibrium_constant,
            description=description
        )

    # ---------------------------------
    # 기본 반응
    # ---------------------------------

    def register_default_reactions(self):

        self.register_reaction(
            name="수소와 요오드의 평형",
            reactants={"H2": 1, "I2": 1},
            products={"HI": 2},
            equilibrium_constant=50.0,
            description="수소와 요오드가 요오드화수소를 형성하는 가역반응의 예시"
        )

        self.register_reaction(
            name="이산화질소 평형",
            reactants={"N2O4": 1},
            products={"NO2": 2},
            equilibrium_constant=0.15,
            description="이산화질소와 사산화이질소 사이의 가역반응 예시"
        )

        self.register_reaction(
            name="일반적인 1대1 평형",
            reactants={"A": 1},
            products={"B": 1},
            equilibrium_constant=1.0,
            description="평형 계산 원리를 보여주는 가상 반응"
        )

    # ---------------------------------
    # 반응 정보
    # ---------------------------------

    def get_reaction(self, name: str):
        if name not in self.reactions:
            raise ValueError(f"등록되지 않은 반응입니다: {name}")

        return self.reactions[name]

    def list_reactions(self) -> List[str]:
        return list(self.reactions.keys())

    # ---------------------------------
    # 반응지수 Q 계산
    #
    # Q = 생성물 농도 항 / 반응물 농도 항
    # ---------------------------------

    def calculate_reaction_quotient(
        self,
        name: str,
        concentrations: Dict[str, float]
    ):

        reaction = self.get_reaction(name)

        numerator = 1.0
        denominator = 1.0

        for substance, coefficient in reaction.products.items():
            concentration = concentrations.get(substance, 0.0)

            if concentration < 0:
                raise ValueError("농도는 음수일 수 없습니다.")

            numerator *= concentration ** coefficient

        for substance, coefficient in reaction.reactants.items():
            concentration = concentrations.get(substance, 0.0)

            if concentration < 0:
                raise ValueError("농도는 음수일 수 없습니다.")

            denominator *= concentration ** coefficient

        if denominator == 0:
            if numerator == 0:
                return 0.0
            return math.inf

        return numerator / denominator

    # ---------------------------------
    # 반응 진행 방향 판단
    # ---------------------------------

    def predict_direction(
        self,
        name: str,
        concentrations: Dict[str, float]
    ):

        reaction = self.get_reaction(name)

        q_value = self.calculate_reaction_quotient(
            name,
            concentrations
        )

        k_value = reaction.equilibrium_constant

        if math.isclose(q_value, k_value, rel_tol=1e-8):
            direction = "평형 상태"
            explanation = "반응지수 Q와 평형상수 K가 같습니다."

        elif q_value < k_value:
            direction = "정반응 방향"
            explanation = "평형에 도달하기 위해 생성물이 증가하는 방향으로 진행됩니다."

        else:
            direction = "역반응 방향"
            explanation = "평형에 도달하기 위해 반응물이 증가하는 방향으로 진행됩니다."

        return {
            "reaction": name,
            "Q": q_value,
            "K": k_value,
            "direction": direction,
            "explanation": explanation
        }

    # ---------------------------------
    # 단순 가역반응 A <-> B
    # 초기 농도와 K를 이용한 평형 농도 계산
    # ---------------------------------

    def calculate_simple_equilibrium(
        self,
        initial_a: float,
        initial_b: float,
        equilibrium_constant: float
    ):

        if initial_a < 0 or initial_b < 0:
            raise ValueError("초기 농도는 음수일 수 없습니다.")

        if equilibrium_constant <= 0:
            raise ValueError("K는 0보다 커야 합니다.")

        # A <-> B
        # A + B 총농도는 일정
        total = initial_a + initial_b

        if total == 0:
            return {
                "equilibrium_a": 0.0,
                "equilibrium_b": 0.0,
                "K": equilibrium_constant
            }

        # K = [B] / [A]
        equilibrium_a = total / (1 + equilibrium_constant)
        equilibrium_b = total - equilibrium_a

        return {
            "equilibrium_a": equilibrium_a,
            "equilibrium_b": equilibrium_b,
            "K": equilibrium_constant,
            "total_concentration": total
        }

    # ---------------------------------
    # 르샤틀리에 원리
    # ---------------------------------

    def predict_le_chatelier(
        self,
        change_type: str,
        affected_side: Optional[str] = None
    ):

        change_type = change_type.lower()

        if change_type == "concentration":
            if affected_side == "reactant":
                return {
                    "direction": "정반응",
                    "explanation": "반응물을 추가하면 추가된 반응물을 소비하는 방향으로 평형이 이동합니다."
                }

            if affected_side == "product":
                return {
                    "direction": "역반응",
                    "explanation": "생성물을 추가하면 추가된 생성물을 소비하는 방향으로 평형이 이동합니다."
                }

            return {
                "direction": "판단 불가",
                "explanation": "반응물 또는 생성물 중 어느 쪽이 변했는지 지정해야 합니다."
            }

        if change_type == "pressure":
            return {
                "direction": "조건에 따라 다름",
                "explanation": "기체 몰수가 적은 쪽으로 평형이 이동할 수 있습니다. 양쪽 기체 몰수가 같으면 영향이 없을 수 있습니다."
            }

        if change_type == "temperature":
            return {
                "direction": "반응의 열 출입에 따라 다름",
                "explanation": "온도 변화는 평형상수 K 자체를 바꿀 수 있습니다. 발열반응인지 흡열반응인지 알아야 합니다."
            }

        if change_type == "catalyst":
            return {
                "direction": "평형 이동 없음",
                "explanation": "촉매는 정반응과 역반응의 속도를 모두 높이며 평형 도달 시간을 줄입니다."
            }

        return {
            "direction": "판단 불가",
            "explanation": "지원하지 않는 변화 유형입니다."
        }

    # ---------------------------------
    # 반응의 평형상수 계산
    # ---------------------------------

    @staticmethod
    def calculate_k_from_concentrations(
        products: Dict[str, float],
        reactants: Dict[str, float],
        concentrations: Dict[str, float]
    ):

        numerator = 1.0
        denominator = 1.0

        for substance, coefficient in products.items():
            concentration = concentrations.get(substance, 0.0)

            if concentration < 0:
                raise ValueError("농도는 음수일 수 없습니다.")

            numerator *= concentration ** coefficient

        for substance, coefficient in reactants.items():
            concentration = concentrations.get(substance, 0.0)

            if concentration < 0:
                raise ValueError("농도는 음수일 수 없습니다.")

            denominator *= concentration ** coefficient

        if denominator == 0:
            raise ValueError("반응물 농도가 0이면 계산할 수 없습니다.")

        return numerator / denominator


# ---------------------------------
# 기본 엔진 생성
# ---------------------------------

def create_equilibrium_engine():
    return EquilibriumEngine()
