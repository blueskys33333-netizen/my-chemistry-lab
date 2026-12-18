
"""
MY CHEMISTRY LAB
Chemical Kinetics Engine

교육용 반응 속도 계산 엔진
- 평균 반응 속도
- 순간 반응 속도 근사
- 반응 차수
- 속도 법칙
- 반응 속도 상수
- 0차 반응
- 1차 반응
- 2차 반응
- 시간에 따른 농도 변화
- 반감기 계산

주의:
이 엔진은 단순 반응 속도 모델이다.
복잡한 반응 메커니즘과 실제 실험 조건은 별도 모델이 필요하다.
"""

from typing import Dict, List
import math


class KineticsEngine:

    def __init__(self):
        self.history: List[dict] = []

    # ---------------------------------
    # 입력값 검증
    # ---------------------------------

    @staticmethod
    def validate_nonnegative(value, name):
        if value < 0:
            raise ValueError(f"{name}은(는) 음수일 수 없습니다.")

    @staticmethod
    def validate_positive(value, name):
        if value <= 0:
            raise ValueError(f"{name}은(는) 0보다 커야 합니다.")

    # ---------------------------------
    # 평균 반응 속도
    # rate = -Δ[A] / Δt
    # ---------------------------------

    def average_rate(
        self,
        initial_concentration: float,
        final_concentration: float,
        initial_time: float,
        final_time: float
    ):

        self.validate_nonnegative(
            initial_concentration, "초기 농도"
        )
        self.validate_nonnegative(
            final_concentration, "최종 농도"
        )

        time_change = final_time - initial_time

        if time_change <= 0:
            raise ValueError("시간 간격은 0보다 커야 합니다.")

        rate = (
            initial_concentration - final_concentration
        ) / time_change

        return {
            "average_rate": rate,
            "concentration_change": (
                final_concentration - initial_concentration
            ),
            "time_change": time_change,
            "unit": "mol/(L·s)"
        }

    # ---------------------------------
    # 속도 법칙
    # rate = k[A]^m[B]^n
    # ---------------------------------

    def rate_law(
        self,
        rate_constant: float,
        concentrations: Dict[str, float],
        orders: Dict[str, float]
    ):

        self.validate_nonnegative(rate_constant, "속도 상수")

        if not concentrations or not orders:
            raise ValueError("농도와 반응 차수 정보가 필요합니다.")

        rate = rate_constant

        for substance, order in orders.items():

            concentration = concentrations.get(substance)

            if concentration is None:
                raise ValueError(
                    f"{substance}의 농도가 입력되지 않았습니다."
                )

            self.validate_nonnegative(
                concentration, f"{substance} 농도"
            )

            if concentration == 0 and order < 0:
                raise ValueError("0 농도에 음의 차수를 적용할 수 없습니다.")

            rate *= concentration ** order

        return {
            "reaction_rate": rate,
            "rate_constant": rate_constant,
            "concentrations": concentrations.copy(),
            "orders": orders.copy()
        }

    # ---------------------------------
    # 실험 데이터로 속도 상수 계산
    # ---------------------------------

    def calculate_rate_constant(
        self,
        measured_rate: float,
        concentrations: Dict[str, float],
        orders: Dict[str, float]
    ):

        self.validate_nonnegative(measured_rate, "측정 반응 속도")

        concentration_term = 1.0

        for substance, order in orders.items():

            if substance not in concentrations:
                raise ValueError(
                    f"{substance}의 농도가 필요합니다."
                )

            concentration = concentrations[substance]

            self.validate_nonnegative(
                concentration, f"{substance} 농도"
            )

            concentration_term *= concentration ** order

        if concentration_term == 0:
            raise ValueError("속도 상수를 계산할 수 없습니다.")

        k = measured_rate / concentration_term

        return {
            "rate_constant": k,
            "measured_rate": measured_rate,
            "unit_note": "단위는 전체 반응 차수에 따라 달라집니다."
        }

    # ---------------------------------
    # 0차 반응
    # [A]t = [A]0 - kt
    # ---------------------------------

    def zero_order(
        self,
        initial_concentration: float,
        rate_constant: float,
        time: float
    ):

        self.validate_nonnegative(initial_concentration, "초기 농도")
        self.validate_nonnegative(rate_constant, "속도 상수")
        self.validate_nonnegative(time, "시간")

        concentration = max(
            0.0,
            initial_concentration - rate_constant * time
        )

        return {
            "concentration": concentration,
            "time": time,
            "reaction_order": 0
        }

    # ---------------------------------
    # 1차 반응
    # [A]t = [A]0 exp(-kt)
    # ---------------------------------

    def first_order(
        self,
        initial_concentration: float,
        rate_constant: float,
        time: float
    ):

        self.validate_nonnegative(initial_concentration, "초기 농도")
        self.validate_nonnegative(rate_constant, "속도 상수")
        self.validate_nonnegative(time, "시간")

        concentration = (
            initial_concentration
            * math.exp(-rate_constant * time)
        )

        return {
            "concentration": concentration,
            "time": time,
            "reaction_order": 1
        }

    # ---------------------------------
    # 2차 반응
    # 1/[A]t = 1/[A]0 + kt
    # ---------------------------------

    def second_order(
        self,
        initial_concentration: float,
        rate_constant: float,
        time: float
    ):

        self.validate_positive(initial_concentration, "초기 농도")
        self.validate_nonnegative(rate_constant, "속도 상수")
        self.validate_nonnegative(time, "시간")

        concentration = 1.0 / (
            1.0 / initial_concentration
            + rate_constant * time
        )

        return {
            "concentration": concentration,
            "time": time,
            "reaction_order": 2
        }

    # ---------------------------------
    # 반감기
    # ---------------------------------

    def half_life(
        self,
        reaction_order: int,
        initial_concentration: float,
        rate_constant: float
    ):

        self.validate_positive(initial_concentration, "초기 농도")
        self.validate_positive(rate_constant, "속도 상수")

        if reaction_order == 0:
            result = initial_concentration / (
                2 * rate_constant
            )

        elif reaction_order == 1:
            result = math.log(2) / rate_constant

        elif reaction_order == 2:
            result = 1 / (
                rate_constant * initial_concentration
            )

        else:
            raise ValueError("0차, 1차, 2차 반응만 지원합니다.")

        return {
            "half_life": result,
            "reaction_order": reaction_order
        }

    # ---------------------------------
    # 시간에 따른 농도 데이터 생성
    # ---------------------------------

    def concentration_over_time(
        self,
        reaction_order: int,
        initial_concentration: float,
        rate_constant: float,
        duration: float,
        steps: int = 100
    ):

        if steps < 2:
            raise ValueError("단계 수는 2 이상이어야 합니다.")

        self.validate_nonnegative(duration, "시간")
        self.validate_nonnegative(
            initial_concentration, "초기 농도"
        )
        self.validate_nonnegative(
            rate_constant, "속도 상수"
        )

        data = []

        for index in range(steps + 1):

            time = duration * index / steps

            if reaction_order == 0:
                result = self.zero_order(
                    initial_concentration,
                    rate_constant,
                    time
                )

            elif reaction_order == 1:
                result = self.first_order(
                    initial_concentration,
                    rate_constant,
                    time
                )

            elif reaction_order == 2:
                if initial_concentration == 0:
                    concentration = 0.0
                else:
                    concentration = 1.0 / (
                        1.0 / initial_concentration
                        + rate_constant * time
                    )

                result = {
                    "concentration": concentration,
                    "time": time,
                    "reaction_order": 2
                }

            else:
                raise ValueError(
                    "0차, 1차, 2차 반응만 지원합니다."
                )

            data.append({
                "time": time,
                "concentration": result["concentration"]
            })

        self.history.append({
            "reaction_order": reaction_order,
            "data": data
        })

        return data

    # ---------------------------------
    # 기록 관리
    # ---------------------------------

    def get_history(self):
        return self.history.copy()

    def clear_history(self):
        self.history.clear()


# ---------------------------------
# 기본 엔진 생성
# ---------------------------------

def create_kinetics_engine():
    return KineticsEngine()
