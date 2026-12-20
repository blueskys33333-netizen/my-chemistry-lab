
"""
MY CHEMISTRY LAB
Phase Transition Engine

고체, 액체, 기체 사이의 상태 변화 계산 엔진.

주의:
- 일정한 압력에서 순수 물질의 상태 변화를 단순화하여 계산한다.
- 실제 물질의 상평형을 완전히 계산하는 전문 열역학 엔진은 아니다.
- 녹는점, 끓는점, 비열, 잠열은 사용자가 제공한 값에 의존한다.
"""

from dataclasses import dataclass, asdict
from typing import Dict, List, Optional
import math


@dataclass
class PhaseMaterial:
    """상변화 계산에 필요한 물질 정보."""

    name: str
    melting_point: float
    boiling_point: float

    solid_specific_heat: float
    liquid_specific_heat: float
    gas_specific_heat: float

    fusion_heat: float
    vaporization_heat: float

    initial_phase: str = "solid"

    def validate(self):
        if self.melting_point >= self.boiling_point:
            raise ValueError("녹는점은 끓는점보다 낮아야 합니다.")

        values = [
            self.solid_specific_heat,
            self.liquid_specific_heat,
            self.gas_specific_heat,
            self.fusion_heat,
            self.vaporization_heat
        ]

        if any(value <= 0 for value in values):
            raise ValueError("비열과 잠열은 양수여야 합니다.")

        if self.initial_phase not in ("solid", "liquid", "gas"):
            raise ValueError("초기 상태가 올바르지 않습니다.")


class PhaseTransitionEngine:
    """물질의 상변화 및 에너지 계산."""

    PHASES = ("solid", "liquid", "gas")

    def __init__(self, material: PhaseMaterial):
        material.validate()
        self.material = material

    def get_phase(self, temperature: float) -> str:
        """온도에 따른 단순 평형 상태를 반환한다."""

        m = self.material

        if temperature < m.melting_point:
            return "solid"

        if temperature == m.melting_point:
            return "solid_liquid"

        if temperature < m.boiling_point:
            return "liquid"

        if temperature == m.boiling_point:
            return "liquid_gas"

        return "gas"

    def get_specific_heat(self, phase: str) -> float:
        m = self.material

        values = {
            "solid": m.solid_specific_heat,
            "liquid": m.liquid_specific_heat,
            "gas": m.gas_specific_heat
        }

        if phase not in values:
            raise ValueError("지원하지 않는 상태입니다.")

        return values[phase]

    def calculate_sensible_heat(
        self,
        mass: float,
        specific_heat: float,
        temperature_change: float
    ) -> float:
        """상변화가 없는 구간의 열량 Q = mcΔT."""

        self._validate_mass(mass)

        if specific_heat <= 0:
            raise ValueError("비열은 양수여야 합니다.")

        return mass * specific_heat * temperature_change

    def calculate_latent_heat(
        self,
        mass: float,
        latent_heat: float,
        fraction: float = 1.0
    ) -> float:
        """상변화에 필요한 잠열 Q = mL."""

        self._validate_mass(mass)

        if latent_heat <= 0:
            raise ValueError("잠열은 양수여야 합니다.")

        if not 0 <= fraction <= 1:
            raise ValueError("상변화 분율은 0~1이어야 합니다.")

        return mass * latent_heat * fraction

    def calculate_heating_energy(
        self,
        mass: float,
        initial_temperature: float,
        final_temperature: float
    ) -> Dict:
        """
        초기 온도에서 최종 온도까지 가열할 때 필요한
        에너지를 계산한다.

        계산 경로는 고체 -> 액체 -> 기체 순서다.
        """

        self._validate_mass(mass)

        if final_temperature < initial_temperature:
            raise ValueError(
                "가열 계산에서는 최종 온도가 초기 온도보다 높아야 합니다."
            )

        m = self.material
        current = initial_temperature
        total_energy = 0.0
        steps = []

        def add_step(name, energy, start, end):
            nonlocal total_energy

            total_energy += energy

            steps.append({
                "process": name,
                "start_temperature": start,
                "end_temperature": end,
                "energy_j": energy
            })

        # 고체 구간
        if current < m.melting_point:
            end = min(final_temperature, m.melting_point)

            if end > current:
                energy = (
                    mass
                    * m.solid_specific_heat
                    * (end - current)
                )

                add_step("고체 가열", energy, current, end)

            current = end

        # 융해 구간
        if (
            current == m.melting_point
            and final_temperature > m.melting_point
        ):
            energy = mass * m.fusion_heat

            add_step(
                "융해",
                energy,
                m.melting_point,
                m.melting_point
            )

            current = m.melting_point

        # 액체 구간
        if (
            current >= m.melting_point
            and current < final_temperature
        ):
            end = min(final_temperature, m.boiling_point)

            if end > current:
                energy = (
                    mass
                    * m.liquid_specific_heat
                    * (end - current)
                )

                add_step("액체 가열", energy, current, end)

            current = end

        # 기화 구간
        if (
            current == m.boiling_point
            and final_temperature > m.boiling_point
        ):
            energy = mass * m.vaporization_heat

            add_step(
                "기화",
                energy,
                m.boiling_point,
                m.boiling_point
            )

            current = m.boiling_point

        # 기체 구간
        if current < final_temperature:
            energy = (
                mass
                * m.gas_specific_heat
                * (final_temperature - current)
            )

            add_step(
                "기체 가열",
                energy,
                current,
                final_temperature
            )

        return {
            "material": m.name,
            "mass_kg": mass,
            "initial_temperature": initial_temperature,
            "final_temperature": final_temperature,
            "total_energy_j": total_energy,
            "steps": steps
        }

    def calculate_cooling_energy(
        self,
        mass: float,
        initial_temperature: float,
        final_temperature: float
    ) -> Dict:
        """냉각 시 방출되는 열에너지의 크기를 계산한다."""

        self._validate_mass(mass)

        if final_temperature > initial_temperature:
            raise ValueError(
                "냉각 계산에서는 최종 온도가 낮아야 합니다."
            )

        result = self.calculate_heating_energy(
            mass,
            final_temperature,
            initial_temperature
        )

        result["process_type"] = "cooling"
        result["released_energy_j"] = result["total_energy_j"]

        return result

    def calculate_phase_fraction(
        self,
        temperature: float,
        progress: float
    ) -> Dict:
        """
        상변화 중 고체/액체/기체의 분율을 계산한다.

        progress는 상변화 진행률이며 0~1 범위다.
        """

        if not 0 <= progress <= 1:
            raise ValueError("진행률은 0~1이어야 합니다.")

        m = self.material

        if temperature == m.melting_point:
            return {
                "solid": 1.0 - progress,
                "liquid": progress,
                "gas": 0.0
            }

        if temperature == m.boiling_point:
            return {
                "solid": 0.0,
                "liquid": 1.0 - progress,
                "gas": progress
            }

        phase = self.get_phase(temperature)

        if phase == "solid_liquid":
            return {
                "solid": 1.0 - progress,
                "liquid": progress,
                "gas": 0.0
            }

        if phase == "liquid_gas":
            return {
                "solid": 0.0,
                "liquid": 1.0 - progress,
                "gas": progress
            }

        return {
            "solid": 1.0 if phase == "solid" else 0.0,
            "liquid": 1.0 if phase == "liquid" else 0.0,
            "gas": 1.0 if phase == "gas" else 0.0
        }

    def generate_heating_curve(
        self,
        mass: float,
        start_temperature: float,
        end_temperature: float,
        points: int = 100
    ) -> List[Dict]:
        """가열 과정의 온도-에너지 데이터를 생성한다."""

        self._validate_mass(mass)

        if end_temperature <= start_temperature:
            raise ValueError("최종 온도는 초기 온도보다 높아야 합니다.")

        if points < 2:
            raise ValueError("points는 2 이상이어야 합니다.")

        data = []

        for i in range(points):
            ratio = i / (points - 1)

            temperature = (
                start_temperature
                + (end_temperature - start_temperature) * ratio
            )

            result = self.calculate_heating_energy(
                mass,
                start_temperature,
                temperature
            )

            data.append({
                "temperature": temperature,
                "energy_j": result["total_energy_j"],
                "phase": self.get_phase(temperature)
            })

        return data

    def calculate_energy_for_temperature(
        self,
        mass: float,
        initial_temperature: float,
        target_temperature: float
    ) -> float:
        """두 온도 사이의 가열 에너지."""

        return self.calculate_heating_energy(
            mass,
            initial_temperature,
            target_temperature
        )["total_energy_j"]

    def get_material_information(self) -> Dict:
        """물질의 상변화 정보를 반환한다."""

        return asdict(self.material)

    def get_phase_diagram_point(
        self,
        temperature: float,
        pressure: float = 101325.0
    ) -> Dict:
        """
        단순 상태점 정보.

        압력에 따른 녹는점과 끓는점 변화는
        아직 계산하지 않는다.
        """

        if pressure <= 0:
            raise ValueError("압력은 양수여야 합니다.")

        return {
            "temperature_k": temperature,
            "pressure_pa": pressure,
            "phase": self.get_phase(temperature),
            "pressure_model": "constant_transition_temperature"
        }

    @staticmethod
    def _validate_mass(mass: float):
        if not math.isfinite(mass) or mass <= 0:
            raise ValueError("질량은 0보다 큰 유한한 값이어야 합니다.")


def create_phase_transition_engine(
    material: PhaseMaterial
) -> PhaseTransitionEngine:
    """상변화 엔진 생성."""

    return PhaseTransitionEngine(material)


def create_water_phase_engine() -> PhaseTransitionEngine:
    """교육용 물 상변화 엔진 생성.

    단위:
    - 온도: °C
    - 비열: J/(kg·K)
    - 잠열: J/kg
    - 질량: kg
    """

    water = PhaseMaterial(
        name="물",
        melting_point=0.0,
        boiling_point=100.0,
        solid_specific_heat=2100.0,
        liquid_specific_heat=4184.0,
        gas_specific_heat=2010.0,
        fusion_heat=334000.0,
        vaporization_heat=2256000.0
    )

    return PhaseTransitionEngine(water)
