
"""
MY CHEMISTRY LAB
Phase Diagram Engine

온도와 압력에 따른 물질의 상평형도 계산 엔진.

주의:
- 기본 모델은 교육용 단순화 모델이다.
- 고체-액체 및 액체-기체 경계는 근사식으로 표현한다.
- 임계점 이후의 초임계 유체는 별도 상태로 표시한다.
- 실제 물질의 정밀한 상태방정식은 사용하지 않는다.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
import math


@dataclass
class PhasePoint:
    temperature: float
    pressure: float
    phase: str


@dataclass
class PhaseBoundary:
    name: str
    temperature_start: float
    temperature_end: float
    pressure_start: float
    pressure_end: float


@dataclass
class CriticalProperties:
    temperature: float
    pressure: float


class PhaseDiagramEngine:

    def __init__(
        self,
        material_name: str,
        triple_temperature: float,
        triple_pressure: float,
        critical_temperature: float,
        critical_pressure: float,
        melting_slope: float = 1.0,
        vaporization_model: str = "clausius_clapeyron",
        latent_heat_vaporization: float = 40000.0,
        molar_mass: float = 0.018015
    ):
        self.material_name = material_name

        self.triple_temperature = triple_temperature
        self.triple_pressure = triple_pressure

        self.critical_temperature = critical_temperature
        self.critical_pressure = critical_pressure

        self.melting_slope = melting_slope
        self.vaporization_model = vaporization_model

        self.latent_heat_vaporization = latent_heat_vaporization
        self.molar_mass = molar_mass

        self.R = 8.314462618

        self._validate()

    def _validate(self):
        values = [
            self.triple_temperature,
            self.triple_pressure,
            self.critical_temperature,
            self.critical_pressure,
            self.melting_slope,
            self.latent_heat_vaporization,
            self.molar_mass
        ]

        if not all(math.isfinite(v) for v in values):
            raise ValueError("모든 물성값은 유한한 숫자여야 합니다.")

        if self.triple_temperature <= 0:
            raise ValueError("삼중점 온도는 켈빈 단위의 양수여야 합니다.")

        if self.triple_pressure <= 0:
            raise ValueError("삼중점 압력은 양수여야 합니다.")

        if self.critical_temperature <= self.triple_temperature:
            raise ValueError("임계 온도는 삼중점 온도보다 높아야 합니다.")

        if self.critical_pressure <= self.triple_pressure:
            raise ValueError("임계 압력은 삼중점 압력보다 높아야 합니다.")

        if self.latent_heat_vaporization <= 0:
            raise ValueError("기화 엔탈피는 양수여야 합니다.")

        if self.molar_mass <= 0:
            raise ValueError("몰질량은 양수여야 합니다.")

        if self.melting_slope <= 0:
            raise ValueError("융해선 기울기는 양수여야 합니다.")

        if self.vaporization_model != "clausius_clapeyron":
            raise ValueError("지원하지 않는 증기압 모델입니다.")

    def _validate_state(self, temperature, pressure):
        if not math.isfinite(temperature) or temperature <= 0:
            raise ValueError("온도는 켈빈 단위의 양수여야 합니다.")

        if not math.isfinite(pressure) or pressure <= 0:
            raise ValueError("압력은 양수여야 합니다.")

    def calculate_sublimation_pressure(self, temperature):
        """
        삼중점 이하의 고체-기체 경계 근사.

        잠열 승화값을 기화 잠열과 융해 잠열의 합으로
        단순 근사하지 않고, 별도 근사 계수를 사용한다.
        """

        if temperature <= 0:
            raise ValueError("온도는 양수여야 합니다.")

        effective_heat = self.latent_heat_vaporization * 1.15

        exponent = (
            -effective_heat / self.R
            * (1 / temperature - 1 / self.triple_temperature)
        )

        exponent = max(min(exponent, 100), -100)

        return self.triple_pressure * math.exp(exponent)

    def calculate_melting_temperature(self, pressure):
        """
        고체-액체 경계의 단순 선형 근사.

        melting_slope는 K/Pa 단위로 취급한다.
        실제 물질에서는 물처럼 기울기가 음수일 수도 있으므로
        이 단순 버전은 양의 기울기만 허용한다.
        """

        if pressure <= 0:
            raise ValueError("압력은 양수여야 합니다.")

        return (
            self.triple_temperature
            + self.melting_slope
            * (pressure - self.triple_pressure)
        )

    def calculate_vaporization_pressure(self, temperature):
        """
        액체-기체 경계의 Clausius-Clapeyron 근사.

        임계점 아래의 영역에서만 사용한다.
        """

        if temperature <= 0:
            raise ValueError("온도는 양수여야 합니다.")

        if temperature >= self.critical_temperature:
            return self.critical_pressure

        exponent = (
            -self.latent_heat_vaporization / self.R
            * (1 / temperature - 1 / self.triple_temperature)
        )

        exponent = max(min(exponent, 100), -100)

        pressure = self.triple_pressure * math.exp(exponent)

        return min(pressure, self.critical_pressure)

    def determine_phase(
        self,
        temperature: float,
        pressure: float
    ) -> str:
        """
        온도와 압력을 입력받아 물질의 상태를 판정한다.
        """

        self._validate_state(temperature, pressure)

        if (
            temperature >= self.critical_temperature
            and pressure >= self.critical_pressure
        ):
            return "supercritical_fluid"

        if temperature < self.triple_temperature:
            sublimation_pressure = (
                self.calculate_sublimation_pressure(temperature)
            )

            if pressure < sublimation_pressure:
                return "gas"

            return "solid"

        melting_temperature = (
            self.calculate_melting_temperature(pressure)
        )

        if temperature < melting_temperature:
            return "solid"

        if temperature >= self.critical_temperature:
            return "gas"

        vapor_pressure = (
            self.calculate_vaporization_pressure(temperature)
        )

        if pressure < vapor_pressure:
            return "gas"

        return "liquid"

    def get_phase_point(
        self,
        temperature: float,
        pressure: float
    ) -> PhasePoint:

        phase = self.determine_phase(temperature, pressure)

        return PhasePoint(
            temperature=temperature,
            pressure=pressure,
            phase=phase
        )

    def generate_vaporization_curve(
        self,
        points: int = 100
    ) -> List[Dict]:

        if points < 2:
            raise ValueError("points는 2 이상이어야 합니다.")

        data = []

        for i in range(points):
            ratio = i / (points - 1)

            temperature = (
                self.triple_temperature
                + (
                    self.critical_temperature
                    - self.triple_temperature
                ) * ratio
            )

            pressure = self.calculate_vaporization_pressure(
                temperature
            )

            data.append({
                "temperature": temperature,
                "pressure": pressure,
                "phase_boundary": "liquid_gas"
            })

        return data

    def generate_sublimation_curve(
        self,
        minimum_temperature: float,
        points: int = 100
    ) -> List[Dict]:

        if minimum_temperature <= 0:
            raise ValueError("최저 온도는 양수여야 합니다.")

        if minimum_temperature >= self.triple_temperature:
            raise ValueError("최저 온도는 삼중점 온도보다 낮아야 합니다.")

        if points < 2:
            raise ValueError("points는 2 이상이어야 합니다.")

        data = []

        for i in range(points):
            ratio = i / (points - 1)

            temperature = (
                minimum_temperature
                + (
                    self.triple_temperature
                    - minimum_temperature
                ) * ratio
            )

            pressure = self.calculate_sublimation_pressure(
                temperature
            )

            data.append({
                "temperature": temperature,
                "pressure": pressure,
                "phase_boundary": "solid_gas"
            })

        return data

    def generate_melting_curve(
        self,
        minimum_pressure: float,
        maximum_pressure: float,
        points: int = 100
    ) -> List[Dict]:

        if minimum_pressure <= 0:
            raise ValueError("최저 압력은 양수여야 합니다.")

        if maximum_pressure <= minimum_pressure:
            raise ValueError("최대 압력이 최저 압력보다 높아야 합니다.")

        if points < 2:
            raise ValueError("points는 2 이상이어야 합니다.")

        data = []

        for i in range(points):
            ratio = i / (points - 1)

            pressure = (
                minimum_pressure
                + (maximum_pressure - minimum_pressure) * ratio
            )

            temperature = self.calculate_melting_temperature(
                pressure
            )

            data.append({
                "temperature": temperature,
                "pressure": pressure,
                "phase_boundary": "solid_liquid"
            })

        return data

    def generate_phase_map(
        self,
        temperature_min: float,
        temperature_max: float,
        pressure_min: float,
        pressure_max: float,
        temperature_points: int = 50,
        pressure_points: int = 50
    ) -> List[Dict]:

        if temperature_min <= 0 or pressure_min <= 0:
            raise ValueError("온도와 압력의 최소값은 양수여야 합니다.")

        if temperature_max <= temperature_min:
            raise ValueError("온도 범위가 올바르지 않습니다.")

        if pressure_max <= pressure_min:
            raise ValueError("압력 범위가 올바르지 않습니다.")

        if temperature_points < 2 or pressure_points < 2:
            raise ValueError("각 점 개수는 2 이상이어야 합니다.")

        data = []

        for ti in range(temperature_points):
            temperature = (
                temperature_min
                + (temperature_max - temperature_min)
                * ti / (temperature_points - 1)
            )

            for pi in range(pressure_points):
                pressure = (
                    pressure_min
                    + (pressure_max - pressure_min)
                    * pi / (pressure_points - 1)
                )

                data.append({
                    "temperature": temperature,
                    "pressure": pressure,
                    "phase": self.determine_phase(
                        temperature,
                        pressure
                    )
                })

        return data

    def get_characteristic_points(self) -> Dict:
        return {
            "material": self.material_name,
            "triple_point": {
                "temperature": self.triple_temperature,
                "pressure": self.triple_pressure
            },
            "critical_point": {
                "temperature": self.critical_temperature,
                "pressure": self.critical_pressure
            }
        }

    def get_summary(self) -> Dict:
        return {
            "material": self.material_name,
            "model": "educational_approximation",
            "temperature_unit": "K",
            "pressure_unit": "Pa",
            "gas_constant": self.R,
            "triple_temperature": self.triple_temperature,
            "triple_pressure": self.triple_pressure,
            "critical_temperature": self.critical_temperature,
            "critical_pressure": self.critical_pressure
        }


def create_water_phase_diagram():
    """
    물의 대표적인 삼중점과 임계점 값을 사용한다.

    융해선은 실제 물과 달리 양의 기울기를 가진
    단순 근사 모델이다.
    """

    return PhaseDiagramEngine(
        material_name="물",
        triple_temperature=273.16,
        triple_pressure=611.657,
        critical_temperature=647.096,
        critical_pressure=22.064e6,
        melting_slope=1e-7,
        latent_heat_vaporization=45050.0,
        molar_mass=0.018015
    )
