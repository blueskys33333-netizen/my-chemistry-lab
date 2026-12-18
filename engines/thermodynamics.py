
"""
MY CHEMISTRY LAB
Thermodynamics Engine

교육용 열역학 계산 엔진
- 열량 계산
- 온도 변화 계산
- 열평형 계산
- 물질의 비열 데이터
- 에너지 보존 기반 계산

주의:
현재 버전은 기본적인 열량 계산 모델이며,
상변화와 화학반응에 따른 열 변화는 별도 엔진에서 처리한다.
"""

from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class Substance:
    name: str
    specific_heat: float
    density: Optional[float] = None
    melting_point: Optional[float] = None
    boiling_point: Optional[float] = None


class ThermodynamicsEngine:

    def __init__(self):
        self.substances: Dict[str, Substance] = {}
        self.register_default_substances()

    # ---------------------------------
    # 물질 데이터
    # ---------------------------------

    def register_substance(
        self,
        name: str,
        specific_heat: float,
        density: Optional[float] = None,
        melting_point: Optional[float] = None,
        boiling_point: Optional[float] = None
    ):
        if specific_heat <= 0:
            raise ValueError("비열은 0보다 커야 합니다.")

        self.substances[name] = Substance(
            name=name,
            specific_heat=specific_heat,
            density=density,
            melting_point=melting_point,
            boiling_point=boiling_point
        )

    def register_default_substances(self):

        # 비열 단위: J/(kg·K)
        data = [
            ("물", 4184, 1000, 0, 100),
            ("얼음", 2100, 917, None, 0),
            ("에탄올", 2440, 789, -114, 78.4),
            ("구리", 385, 8960, 1084.6, 2562),
            ("철", 449, 7874, 1538, 2862),
            ("알루미늄", 900, 2700, 660.3, 2470),
            ("공기", 1005, 1.225, None, None),
            ("유리", 840, 2500, None, None),
        ]

        for item in data:
            self.register_substance(
                name=item[0],
                specific_heat=item[1],
                density=item[2],
                melting_point=item[3],
                boiling_point=item[4]
            )

    def get_substance(self, name: str) -> Substance:
        if name not in self.substances:
            raise ValueError(f"등록되지 않은 물질입니다: {name}")

        return self.substances[name]

    def list_substances(self):
        return list(self.substances.keys())

    # ---------------------------------
    # 열량 계산
    # Q = mcΔT
    # ---------------------------------

    def calculate_heat(
        self,
        mass_kg: float,
        specific_heat: float,
        initial_temp: float,
        final_temp: float
    ):

        if mass_kg < 0:
            raise ValueError("질량은 음수일 수 없습니다.")

        if specific_heat <= 0:
            raise ValueError("비열은 0보다 커야 합니다.")

        delta_temp = final_temp - initial_temp
        heat = mass_kg * specific_heat * delta_temp

        return {
            "heat_joules": heat,
            "heat_kj": heat / 1000,
            "temperature_change": delta_temp,
            "direction": (
                "흡수" if heat > 0
                else "방출" if heat < 0
                else "변화 없음"
            )
        }

    def calculate_substance_heat(
        self,
        name: str,
        mass_kg: float,
        initial_temp: float,
        final_temp: float
    ):

        substance = self.get_substance(name)

        return self.calculate_heat(
            mass_kg=mass_kg,
            specific_heat=substance.specific_heat,
            initial_temp=initial_temp,
            final_temp=final_temp
        )

    # ---------------------------------
    # 최종 온도 계산
    # Q = mcΔT
    # ---------------------------------

    def calculate_final_temperature(
        self,
        mass_kg: float,
        specific_heat: float,
        initial_temp: float,
        heat_joules: float
    ):

        if mass_kg <= 0:
            raise ValueError("질량은 0보다 커야 합니다.")

        if specific_heat <= 0:
            raise ValueError("비열은 0보다 커야 합니다.")

        temperature_change = (
            heat_joules / (mass_kg * specific_heat)
        )

        return {
            "initial_temperature": initial_temp,
            "final_temperature": initial_temp + temperature_change,
            "temperature_change": temperature_change
        }

    # ---------------------------------
    # 두 물질의 열평형
    # 외부로 열이 손실되지 않는다고 가정
    # ---------------------------------

    def calculate_thermal_equilibrium(
        self,
        mass_a: float,
        specific_heat_a: float,
        temp_a: float,
        mass_b: float,
        specific_heat_b: float,
        temp_b: float
    ):

        if mass_a <= 0 or mass_b <= 0:
            raise ValueError("두 물질의 질량은 0보다 커야 합니다.")

        if specific_heat_a <= 0 or specific_heat_b <= 0:
            raise ValueError("비열은 0보다 커야 합니다.")

        capacity_a = mass_a * specific_heat_a
        capacity_b = mass_b * specific_heat_b

        final_temp = (
            capacity_a * temp_a + capacity_b * temp_b
        ) / (capacity_a + capacity_b)

        heat_a = capacity_a * (final_temp - temp_a)
        heat_b = capacity_b * (final_temp - temp_b)

        return {
            "equilibrium_temperature": final_temp,
            "heat_a": heat_a,
            "heat_b": heat_b,
            "energy_balance": heat_a + heat_b
        }

    # ---------------------------------
    # 열에너지 저장량
    # ---------------------------------

    def thermal_energy(
        self,
        mass_kg: float,
        specific_heat: float,
        temperature: float,
        reference_temperature: float = 0.0
    ):

        if mass_kg < 0 or specific_heat <= 0:
            raise ValueError("질량과 비열을 확인하세요.")

        energy = (
            mass_kg
            * specific_heat
            * (temperature - reference_temperature)
        )

        return {
            "energy_joules": energy,
            "energy_kj": energy / 1000,
            "reference_temperature": reference_temperature
        }

    # ---------------------------------
    # 단위 변환
    # ---------------------------------

    @staticmethod
    def celsius_to_kelvin(celsius: float):
        return celsius + 273.15

    @staticmethod
    def kelvin_to_celsius(kelvin: float):
        if kelvin < 0:
            raise ValueError("절대온도는 0 K보다 작을 수 없습니다.")

        return kelvin - 273.15

    @staticmethod
    def joules_to_kilojoules(joules: float):
        return joules / 1000


# ---------------------------------
# 기본 엔진 생성 함수
# ---------------------------------

def create_thermodynamics_engine():
    return ThermodynamicsEngine()
