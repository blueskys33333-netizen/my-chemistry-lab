
"""
MY CHEMISTRY LAB
Gas Simulation Engine

교육용 기체 상태 계산 엔진
- 이상기체 상태방정식
- 보일 법칙
- 샤를 법칙
- 압력-온도 관계
- 기체 밀도 계산
- 기체 혼합물의 부분압력
- 기체 상태 데이터 분석

단위:
압력: Pa
부피: m^3
온도: K
물질량: mol
기체상수: J/(mol K)
"""

from dataclasses import dataclass
from typing import Dict
import math


@dataclass
class GasState:
    pressure: float
    volume: float
    temperature: float
    moles: float


class GasEngine:

    R = 8.314462618  # J/(mol K)

    def __init__(self):
        self.history = []
        self.gas_data = {
            "수소": {"molar_mass": 0.002016},
            "헬륨": {"molar_mass": 0.004003},
            "질소": {"molar_mass": 0.028014},
            "산소": {"molar_mass": 0.031998},
            "이산화탄소": {"molar_mass": 0.04401},
            "아르곤": {"molar_mass": 0.039948},
        }

    # ---------------------------------
    # 입력값 검증
    # ---------------------------------

    @staticmethod
    def _validate_positive(value, name):
        if value <= 0:
            raise ValueError(f"{name}은(는) 0보다 커야 합니다.")

    @staticmethod
    def celsius_to_kelvin(celsius):
        kelvin = celsius + 273.15

        if kelvin <= 0:
            raise ValueError("온도는 절대영도보다 높아야 합니다.")

        return kelvin

    @staticmethod
    def kelvin_to_celsius(kelvin):
        if kelvin <= 0:
            raise ValueError("온도는 0 K보다 커야 합니다.")

        return kelvin - 273.15

    # ---------------------------------
    # 이상기체 상태방정식
    # PV = nRT
    # ---------------------------------

    def ideal_gas_law(
        self,
        pressure=None,
        volume=None,
        moles=None,
        temperature=None
    ):

        values = {
            "pressure": pressure,
            "volume": volume,
            "moles": moles,
            "temperature": temperature
        }

        missing = [
            key for key, value in values.items()
            if value is None
        ]

        if len(missing) != 1:
            raise ValueError("네 변수 중 정확히 하나만 비워야 합니다.")

        for key, value in values.items():
            if value is not None:
                self._validate_positive(value, key)

        if pressure is None:
            pressure = moles * self.R * temperature / volume

        elif volume is None:
            volume = moles * self.R * temperature / pressure

        elif moles is None:
            moles = pressure * volume / (self.R * temperature)

        elif temperature is None:
            temperature = pressure * volume / (moles * self.R)

        result = {
            "pressure_pa": pressure,
            "pressure_kpa": pressure / 1000,
            "volume_m3": volume,
            "volume_liter": volume * 1000,
            "moles": moles,
            "temperature_k": temperature,
            "temperature_c": temperature - 273.15
        }

        self.history.append(result)
        return result

    # ---------------------------------
    # 보일 법칙
    # P1V1 = P2V2
    # ---------------------------------

    def boyles_law(
        self,
        pressure1,
        volume1,
        pressure2=None,
        volume2=None
    ):

        self._validate_positive(pressure1, "압력")
        self._validate_positive(volume1, "부피")

        if (pressure2 is None) == (volume2 is None):
            raise ValueError("압력2 또는 부피2 중 하나만 입력하세요.")

        if pressure2 is None:
            self._validate_positive(volume2, "부피2")
            pressure2 = pressure1 * volume1 / volume2

        else:
            self._validate_positive(pressure2, "압력2")
            volume2 = pressure1 * volume1 / pressure2

        return {
            "pressure1": pressure1,
            "volume1": volume1,
            "pressure2": pressure2,
            "volume2": volume2
        }

    # ---------------------------------
    # 샤를 법칙
    # V1/T1 = V2/T2
    # ---------------------------------

    def charles_law(
        self,
        volume1,
        temperature1,
        temperature2,
        volume2=None
    ):

        self._validate_positive(volume1, "부피")
        self._validate_positive(temperature1, "온도1")
        self._validate_positive(temperature2, "온도2")

        calculated_volume = (
            volume1 * temperature2 / temperature1
        )

        if volume2 is not None:
            self._validate_positive(volume2, "부피2")

            calculated_volume = volume2

        return {
            "volume1": volume1,
            "temperature1": temperature1,
            "temperature2": temperature2,
            "calculated_volume2": calculated_volume,
            "expected_volume2": (
                volume1 * temperature2 / temperature1
            )
        }

    # ---------------------------------
    # 압력-온도 관계
    # P1/T1 = P2/T2
    # ---------------------------------

    def pressure_temperature_law(
        self,
        pressure1,
        temperature1,
        temperature2
    ):

        self._validate_positive(pressure1, "압력")
        self._validate_positive(temperature1, "온도1")
        self._validate_positive(temperature2, "온도2")

        pressure2 = (
            pressure1 * temperature2 / temperature1
        )

        return {
            "pressure1": pressure1,
            "temperature1": temperature1,
            "temperature2": temperature2,
            "pressure2": pressure2
        }

    # ---------------------------------
    # 기체 밀도 계산
    # rho = PM / RT
    # ---------------------------------

    def calculate_density(
        self,
        pressure,
        molar_mass,
        temperature
    ):

        self._validate_positive(pressure, "압력")
        self._validate_positive(molar_mass, "몰질량")
        self._validate_positive(temperature, "온도")

        density = (
            pressure * molar_mass
            / (self.R * temperature)
        )

        return {
            "density_kg_m3": density,
            "density_g_liter": density
        }

    # ---------------------------------
    # 기체 부분압력
    # 돌턴의 부분압력 법칙
    # ---------------------------------

    def partial_pressures(
        self,
        gas_moles: Dict[str, float],
        total_pressure: float
    ):

        self._validate_positive(total_pressure, "전체 압력")

        if not gas_moles:
            raise ValueError("기체 정보가 필요합니다.")

        if any(amount < 0 for amount in gas_moles.values()):
            raise ValueError("몰수는 음수일 수 없습니다.")

        total_moles = sum(gas_moles.values())

        if total_moles <= 0:
            raise ValueError("전체 몰수는 0보다 커야 합니다.")

        results = {}

        for gas, amount in gas_moles.items():
            fraction = amount / total_moles

            results[gas] = {
                "mole_fraction": fraction,
                "partial_pressure_pa": fraction * total_pressure
            }

        return {
            "total_moles": total_moles,
            "total_pressure_pa": total_pressure,
            "gases": results
        }

    # ---------------------------------
    # 기체 혼합물 몰질량
    # ---------------------------------

    def calculate_mixture_molar_mass(
        self,
        gas_moles: Dict[str, float],
        molar_masses: Dict[str, float]
    ):

        total_moles = sum(gas_moles.values())

        if total_moles <= 0:
            raise ValueError("전체 몰수는 0보다 커야 합니다.")

        total_mass = 0.0

        for gas, amount in gas_moles.items():

            if amount < 0:
                raise ValueError("몰수는 음수일 수 없습니다.")

            if gas not in molar_masses:
                raise ValueError(f"{gas}의 몰질량이 없습니다.")

            self._validate_positive(
                molar_masses[gas],
                f"{gas} 몰질량"
            )

            total_mass += amount * molar_masses[gas]

        return total_mass / total_moles

    # ---------------------------------
    # 등록된 기체 정보
    # ---------------------------------

    def list_gases(self):
        return list(self.gas_data.keys())

    def get_gas(self, name):

        if name not in self.gas_data:
            raise ValueError(f"등록되지 않은 기체입니다: {name}")

        return self.gas_data[name].copy()

    # ---------------------------------
    # 기록 관리
    # ---------------------------------

    def get_history(self):
        return self.history.copy()

    def clear_history(self):
        self.history.clear()


# ---------------------------------
# 기본 엔진 생성 함수
# ---------------------------------

def create_gas_engine():
    return GasEngine()
