
"""
MY CHEMISTRY LAB
Measurement Engine

교육용 실험 측정 도구 엔진

지원 도구:
- 온도계
- 압력계
- 전자저울
- 부피 측정기
- pH 측정기
- 입자 간 거리 측정
- 밀도 측정
- 측정 기록 관리
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
import math


@dataclass
class Measurement:
    instrument: str
    value: float
    unit: str
    timestamp: Optional[float] = None


class MeasurementEngine:

    def __init__(self):
        self.history: List[dict] = []

        self.instruments = {
            "온도계": "temperature",
            "압력계": "pressure",
            "전자저울": "mass",
            "부피 측정기": "volume",
            "pH 측정기": "ph",
            "거리 측정기": "distance",
        }

    # ---------------------------------
    # 입력값 검증
    # ---------------------------------

    @staticmethod
    def validate_finite(value, name):
        if not math.isfinite(value):
            raise ValueError(f"{name}은 유효한 숫자여야 합니다.")

    @staticmethod
    def validate_nonnegative(value, name):
        MeasurementEngine.validate_finite(value, name)

        if value < 0:
            raise ValueError(f"{name}은 음수일 수 없습니다.")

    # ---------------------------------
    # 온도계
    # ---------------------------------

    def measure_temperature(
        self,
        temperature_celsius: float
    ):

        self.validate_finite(
            temperature_celsius, "온도"
        )

        if temperature_celsius < -273.15:
            raise ValueError("절대영도보다 낮을 수 없습니다.")

        result = {
            "instrument": "온도계",
            "celsius": temperature_celsius,
            "kelvin": temperature_celsius + 273.15,
            "unit": "°C"
        }

        self.record(result)
        return result

    # ---------------------------------
    # 압력계
    # ---------------------------------

    def measure_pressure(
        self,
        pressure_pa: float
    ):

        self.validate_nonnegative(
            pressure_pa, "압력"
        )

        result = {
            "instrument": "압력계",
            "pascal": pressure_pa,
            "kilopascal": pressure_pa / 1000,
            "bar": pressure_pa / 100000,
            "atmosphere": pressure_pa / 101325,
            "unit": "Pa"
        }

        self.record(result)
        return result

    # ---------------------------------
    # 전자저울
    # ---------------------------------

    def measure_mass(
        self,
        mass_gram: float
    ):

        self.validate_nonnegative(
            mass_gram, "질량"
        )

        result = {
            "instrument": "전자저울",
            "gram": mass_gram,
            "kilogram": mass_gram / 1000,
            "milligram": mass_gram * 1000,
            "unit": "g"
        }

        self.record(result)
        return result

    # ---------------------------------
    # 부피 측정기
    # ---------------------------------

    def measure_volume(
        self,
        volume_ml: float
    ):

        self.validate_nonnegative(
            volume_ml, "부피"
        )

        result = {
            "instrument": "부피 측정기",
            "milliliter": volume_ml,
            "liter": volume_ml / 1000,
            "cubic_meter": volume_ml / 1000000,
            "unit": "mL"
        }

        self.record(result)
        return result

    # ---------------------------------
    # pH 측정기
    # ---------------------------------

    def measure_ph(
        self,
        ph: float
    ):

        self.validate_finite(ph, "pH")

        if not 0 <= ph <= 14:
            raise ValueError(
                "이 교육용 수용액 모델은 pH 0~14 범위를 사용합니다."
            )

        if ph < 7:
            state = "산성"

        elif ph > 7:
            state = "염기성"

        else:
            state = "중성"

        result = {
            "instrument": "pH 측정기",
            "ph": ph,
            "state": state,
            "unit": "pH"
        }

        self.record(result)
        return result

    # ---------------------------------
    # 거리 측정기
    # ---------------------------------

    def measure_distance(
        self,
        distance_meter: float
    ):

        self.validate_nonnegative(
            distance_meter, "거리"
        )

        result = {
            "instrument": "거리 측정기",
            "meter": distance_meter,
            "centimeter": distance_meter * 100,
            "millimeter": distance_meter * 1000,
            "nanometer": distance_meter * 1e9,
            "unit": "m"
        }

        self.record(result)
        return result

    # ---------------------------------
    # 밀도 측정
    # density = mass / volume
    # ---------------------------------

    def measure_density(
        self,
        mass_gram: float,
        volume_ml: float
    ):

        self.validate_nonnegative(
            mass_gram, "질량"
        )

        if volume_ml <= 0:
            raise ValueError("부피는 0보다 커야 합니다.")

        density = mass_gram / volume_ml

        result = {
            "instrument": "밀도 측정",
            "mass_g": mass_gram,
            "volume_ml": volume_ml,
            "density_g_ml": density,
            "density_kg_m3": density * 1000,
            "unit": "g/mL"
        }

        self.record(result)
        return result

    # ---------------------------------
    # 여러 측정값 비교
    # ---------------------------------

    def compare_measurements(
        self,
        values: List[float]
    ):

        if not values:
            raise ValueError("비교할 측정값이 없습니다.")

        for value in values:
            self.validate_finite(value, "측정값")

        average = sum(values) / len(values)

        variance = sum(
            (value - average) ** 2
            for value in values
        ) / len(values)

        standard_deviation = math.sqrt(variance)

        return {
            "count": len(values),
            "average": average,
            "minimum": min(values),
            "maximum": max(values),
            "range": max(values) - min(values),
            "standard_deviation": standard_deviation
        }

    # ---------------------------------
    # 측정 기록 저장
    # ---------------------------------

    def record(self, result: dict):
        self.history.append(result.copy())

    def get_history(self):
        return self.history.copy()

    def get_latest_measurement(self):

        if not self.history:
            return None

        return self.history[-1].copy()

    def clear_history(self):
        self.history.clear()

    # ---------------------------------
    # 도구 목록
    # ---------------------------------

    def list_instruments(self):
        return self.instruments.copy()

    def get_instrument(self, name):

        if name not in self.instruments:
            raise ValueError(
                f"등록되지 않은 측정 도구입니다: {name}"
            )

        return {
            "name": name,
            "type": self.instruments[name]
        }


# ---------------------------------
# 기본 엔진 생성
# ---------------------------------

def create_measurement_engine():
    return MeasurementEngine()
