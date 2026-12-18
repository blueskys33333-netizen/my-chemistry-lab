
"""
MY CHEMISTRY LAB
Solution Engine

교육용 용액 계산 엔진
- 몰농도 계산
- 몰수 계산
- 질량과 몰수 변환
- 희석 계산
- 용액 혼합
- 질량 퍼센트 농도
- ppm 계산
- 용액 데이터 관리

단위:
부피: L
질량: g
몰질량: g/mol
몰농도: mol/L
"""

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class Solution:
    name: str
    volume_l: float
    concentration: float
    solute_moles: float


class SolutionEngine:

    def __init__(self):
        self.solutions: Dict[str, Solution] = {}
        self.history: List[dict] = []

        self.molar_masses = {
            "물": 18.015,
            "염화나트륨": 58.44,
            "포도당": 180.156,
            "설탕": 342.30,
            "에탄올": 46.07,
            "아세트산": 60.052,
            "염화수소": 36.46,
            "암모니아": 17.031,
            "탄산칼슘": 100.086
        }

    # ---------------------------------
    # 입력값 검증
    # ---------------------------------

    @staticmethod
    def validate_positive(value, name):
        if value <= 0:
            raise ValueError(f"{name}은(는) 0보다 커야 합니다.")

    @staticmethod
    def validate_nonnegative(value, name):
        if value < 0:
            raise ValueError(f"{name}은(는) 음수일 수 없습니다.")

    # ---------------------------------
    # 몰농도 계산
    # M = n / V
    # ---------------------------------

    def calculate_molarity(
        self,
        moles: float,
        volume_l: float
    ):

        self.validate_nonnegative(moles, "몰수")
        self.validate_positive(volume_l, "부피")

        molarity = moles / volume_l

        return {
            "moles": moles,
            "volume_l": volume_l,
            "molarity": molarity,
            "unit": "mol/L"
        }

    # ---------------------------------
    # 몰수 계산
    # n = M × V
    # ---------------------------------

    def calculate_moles(
        self,
        molarity: float,
        volume_l: float
    ):

        self.validate_nonnegative(molarity, "몰농도")
        self.validate_positive(volume_l, "부피")

        moles = molarity * volume_l

        return {
            "molarity": molarity,
            "volume_l": volume_l,
            "moles": moles
        }

    # ---------------------------------
    # 질량에서 몰수 계산
    # n = m / M
    # ---------------------------------

    def mass_to_moles(
        self,
        mass_g: float,
        molar_mass: float
    ):

        self.validate_nonnegative(mass_g, "질량")
        self.validate_positive(molar_mass, "몰질량")

        moles = mass_g / molar_mass

        return {
            "mass_g": mass_g,
            "molar_mass": molar_mass,
            "moles": moles
        }

    # ---------------------------------
    # 몰수에서 질량 계산
    # m = n × M
    # ---------------------------------

    def moles_to_mass(
        self,
        moles: float,
        molar_mass: float
    ):

        self.validate_nonnegative(moles, "몰수")
        self.validate_positive(molar_mass, "몰질량")

        mass = moles * molar_mass

        return {
            "moles": moles,
            "molar_mass": molar_mass,
            "mass_g": mass
        }

    # ---------------------------------
    # 희석 계산
    # M1V1 = M2V2
    # ---------------------------------

    def dilution(
        self,
        initial_molarity: float,
        initial_volume: float,
        final_volume: float
    ):

        self.validate_nonnegative(
            initial_molarity, "초기 몰농도"
        )
        self.validate_positive(
            initial_volume, "초기 부피"
        )
        self.validate_positive(
            final_volume, "최종 부피"
        )

        final_molarity = (
            initial_molarity
            * initial_volume
            / final_volume
        )

        return {
            "initial_molarity": initial_molarity,
            "initial_volume": initial_volume,
            "final_volume": final_volume,
            "final_molarity": final_molarity,
            "dilution_factor": (
                final_volume / initial_volume
            )
        }

    # ---------------------------------
    # 두 용액 혼합
    # 동일한 용질이 반응하지 않고 섞이는 경우
    # ---------------------------------

    def mix_solutions(
        self,
        molarity_a: float,
        volume_a: float,
        molarity_b: float,
        volume_b: float
    ):

        self.validate_nonnegative(molarity_a, "농도 A")
        self.validate_nonnegative(molarity_b, "농도 B")
        self.validate_positive(volume_a, "부피 A")
        self.validate_positive(volume_b, "부피 B")

        moles_a = molarity_a * volume_a
        moles_b = molarity_b * volume_b

        total_moles = moles_a + moles_b
        total_volume = volume_a + volume_b

        final_molarity = total_moles / total_volume

        result = {
            "moles_a": moles_a,
            "moles_b": moles_b,
            "total_moles": total_moles,
            "total_volume_l": total_volume,
            "final_molarity": final_molarity
        }

        self.history.append(result.copy())

        return result

    # ---------------------------------
    # 질량 퍼센트 농도
    # ---------------------------------

    def mass_percent(
        self,
        solute_mass_g: float,
        solution_mass_g: float
    ):

        self.validate_nonnegative(
            solute_mass_g, "용질 질량"
        )
        self.validate_positive(
            solution_mass_g, "용액 질량"
        )

        if solute_mass_g > solution_mass_g:
            raise ValueError("용질 질량은 용액 질량보다 클 수 없습니다.")

        percentage = (
            solute_mass_g / solution_mass_g
        ) * 100

        return {
            "solute_mass_g": solute_mass_g,
            "solution_mass_g": solution_mass_g,
            "mass_percent": percentage
        }

    # ---------------------------------
    # ppm 계산
    # ---------------------------------

    def calculate_ppm(
        self,
        solute_mass_mg: float,
        solution_mass_kg: float
    ):

        self.validate_nonnegative(
            solute_mass_mg, "용질 질량"
        )
        self.validate_positive(
            solution_mass_kg, "용액 질량"
        )

        ppm = solute_mass_mg / solution_mass_kg

        return {
            "ppm": ppm,
            "solute_mass_mg": solute_mass_mg,
            "solution_mass_kg": solution_mass_kg
        }

    # ---------------------------------
    # 용액 저장
    # ---------------------------------

    def create_solution(
        self,
        name: str,
        volume_l: float,
        concentration: float
    ):

        if not name.strip():
            raise ValueError("용액 이름을 입력하세요.")

        self.validate_positive(volume_l, "부피")
        self.validate_nonnegative(concentration, "몰농도")

        moles = concentration * volume_l

        solution = Solution(
            name=name,
            volume_l=volume_l,
            concentration=concentration,
            solute_moles=moles
        )

        self.solutions[name] = solution

        return self.get_solution(name)

    def get_solution(self, name: str):

        if name not in self.solutions:
            raise ValueError("저장된 용액을 찾을 수 없습니다.")

        solution = self.solutions[name]

        return {
            "name": solution.name,
            "volume_l": solution.volume_l,
            "concentration": solution.concentration,
            "solute_moles": solution.solute_moles
        }

    def list_solutions(self):
        return list(self.solutions.keys())

    def remove_solution(self, name: str):

        if name not in self.solutions:
            return False

        del self.solutions[name]
        return True

    # ---------------------------------
    # 등록된 물질 정보
    # ---------------------------------

    def get_molar_mass(self, substance: str):

        if substance not in self.molar_masses:
            raise ValueError(
                f"등록되지 않은 물질입니다: {substance}"
            )

        return self.molar_masses[substance]

    def list_substances(self):
        return list(self.molar_masses.keys())

    # ---------------------------------
    # 계산 기록
    # ---------------------------------

    def get_history(self):
        return self.history.copy()

    def clear_history(self):
        self.history.clear()


# ---------------------------------
# 기본 엔진 생성
# ---------------------------------

def create_solution_engine():
    return SolutionEngine()
