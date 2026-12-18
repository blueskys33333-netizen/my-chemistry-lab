
"""
MY CHEMISTRY LAB
Reaction Engine

교육용 화학 반응 계산 엔진.
반응식의 원자 수 보존과 반응 진행량을 계산한다.

현재 지원:
- 균형 잡힌 반응식 검증
- 제한 반응물 계산
- 이론적 생성물 계산
- 원자 수 보존 확인

주의:
이 엔진은 등록된 반응식만 계산한다.
임의의 화학 반응을 예측하지 않는다.
"""

from fractions import Fraction
from math import gcd
from functools import reduce


class Reaction:
    def __init__(self, name, reactants, products):
        self.name = name
        self.reactants = reactants
        self.products = products


class ReactionEngine:

    def __init__(self):
        self.reactions = {}

    def register_reaction(self, reaction):
        self.reactions[reaction.name] = reaction

    def get_reaction(self, name):
        return self.reactions.get(name)

    @staticmethod
    def atom_count(formula):
        """
        간단한 화학식의 원자 수를 계산한다.
        괄호가 포함된 복합 화학식은 아직 지원하지 않는다.
        """
        import re

        tokens = re.findall(r"([A-Z][a-z]?)(\d*)", formula)

        if not tokens or "".join(
            element + count for element, count in tokens
        ) != formula:
            raise ValueError(
                f"지원하지 않는 화학식: {formula}"
            )

        result = {}

        for element, count in tokens:
            result[element] = (
                result.get(element, 0) +
                int(count) if count else
                result.get(element, 0) + 1
            )

        return result

    @staticmethod
    def normalize_coefficients(coefficients):
        values = [Fraction(x) for x in coefficients]

        denominator = 1

        for value in values:
            denominator = (
                denominator * value.denominator //
                gcd(denominator, value.denominator)
            )

        integers = [
            int(value * denominator)
            for value in values
        ]

        common = reduce(gcd, integers)

        return [value // common for value in integers]

    def validate_reaction(self, reaction):
        left = {}
        right = {}

        for formula, coefficient in reaction.reactants.items():
            atoms = self.atom_count(formula)

            for element, count in atoms.items():
                left[element] = (
                    left.get(element, 0) +
                    count * coefficient
                )

        for formula, coefficient in reaction.products.items():
            atoms = self.atom_count(formula)

            for element, count in atoms.items():
                right[element] = (
                    right.get(element, 0) +
                    count * coefficient
                )

        return left == right

    def calculate(self, reaction_name, available_moles):
        reaction = self.get_reaction(reaction_name)

        if reaction is None:
            raise ValueError("등록되지 않은 반응입니다.")

        if not self.validate_reaction(reaction):
            raise ValueError("반응식의 원자 수가 보존되지 않습니다.")

        ratios = []

        for substance, coefficient in reaction.reactants.items():
            amount = available_moles.get(substance, 0)

            if amount < 0:
                raise ValueError("물질의 몰수는 음수일 수 없습니다.")

            if coefficient <= 0:
                raise ValueError("반응 계수는 양수여야 합니다.")

            ratios.append(amount / coefficient)

        if not ratios:
            raise ValueError("반응물이 없습니다.")

        reaction_extent = min(ratios)

        consumed = {
            substance: reaction_extent * coefficient
            for substance, coefficient in reaction.reactants.items()
        }

        produced = {
            substance: reaction_extent * coefficient
            for substance, coefficient in reaction.products.items()
        }

        remaining = {
            substance: available_moles.get(substance, 0) -
            consumed[substance]
            for substance in reaction.reactants
        }

        return {
            "reaction": reaction.name,
            "reaction_extent": reaction_extent,
            "consumed": consumed,
            "produced": produced,
            "remaining": remaining
        }


def create_default_engine():
    engine = ReactionEngine()

    engine.register_reaction(
        Reaction(
            name="물의 생성",
            reactants={
                "H2": 2,
                "O2": 1
            },
            products={
                "H2O": 2
            }
        )
    )

    engine.register_reaction(
        Reaction(
            name="이산화탄소 생성",
            reactants={
                "C": 1,
                "O2": 1
            },
            products={
                "CO2": 1
            }
        )
    )

    engine.register_reaction(
        Reaction(
            name="염화수소 생성",
            reactants={
                "H2": 1,
                "Cl2": 1
            },
            products={
                "HCl": 2
            }
        )
    )

    return engine
