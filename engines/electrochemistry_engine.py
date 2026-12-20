
"""
MY CHEMISTRY LAB
Electrochemistry Engine

교육용 전기화학 계산 엔진.

지원 기능:
- 산화 및 환원 개념 판정
- 표준 환원 전위 관리
- 전지 전압 계산
- 네른스트 방정식
- 전하량 및 전자 몰수 계산
- 패러데이 법칙에 따른 이론적 물질량 계산

주의:
이 모듈은 이론적 계산 도구이며 실제 전기화학 장치의
작동 조건이나 안전한 실험 절차를 결정하지 않는다.
"""

from dataclasses import dataclass, asdict
from typing import Dict, List, Optional
import math


FARADAY_CONSTANT = 96485.33212
GAS_CONSTANT = 8.314462618


@dataclass
class HalfCell:
    """반쪽 전지 정보."""

    name: str
    reaction: str
    standard_reduction_potential: float
    electrons_transferred: int = 1

    def validate(self):
        if not self.name:
            raise ValueError("반쪽 전지 이름이 필요합니다.")

        if not math.isfinite(self.standard_reduction_potential):
            raise ValueError("전극 전위가 올바르지 않습니다.")

        if self.electrons_transferred <= 0:
            raise ValueError("전자 수는 양수여야 합니다.")


@dataclass
class RedoxPair:
    """산화·환원 반응의 반쪽 반응 쌍."""

    oxidation_reaction: str
    reduction_reaction: str
    electrons_transferred: int

    def validate(self):
        if self.electrons_transferred <= 0:
            raise ValueError("전자 수는 양수여야 합니다.")


class ElectrochemistryEngine:
    """전기화학 계산 클래스."""

    def __init__(
        self,
        temperature: float = 298.15
    ):
        self.temperature = temperature
        self.half_cells = {}

        self._validate_temperature()

    def _validate_temperature(self):
        if (
            not math.isfinite(self.temperature)
            or self.temperature <= 0
        ):
            raise ValueError("온도는 켈빈 단위의 양수여야 합니다.")

    def set_temperature(self, temperature: float):
        """계산 온도를 변경한다."""

        if not math.isfinite(temperature) or temperature <= 0:
            raise ValueError("온도는 켈빈 단위의 양수여야 합니다.")

        self.temperature = temperature

    def register_half_cell(self, half_cell: HalfCell):
        """반쪽 전지를 등록한다."""

        half_cell.validate()
        self.half_cells[half_cell.name] = half_cell

    def remove_half_cell(self, name: str):
        if name not in self.half_cells:
            raise KeyError("등록되지 않은 반쪽 전지입니다.")

        del self.half_cells[name]

    def get_half_cell(self, name: str) -> HalfCell:
        if name not in self.half_cells:
            raise KeyError(f"반쪽 전지를 찾을 수 없습니다: {name}")

        return self.half_cells[name]

    def list_half_cells(self) -> List[Dict]:
        return [
            asdict(item)
            for item in self.half_cells.values()
        ]

    def calculate_standard_cell_voltage(
        self,
        cathode_name: str,
        anode_name: str
    ) -> Dict:
        """
        표준 전지 전압 계산.

        E°cell = E°cathode - E°anode

        두 값 모두 표준 환원 전위로 입력한다.
        """

        cathode = self.get_half_cell(cathode_name)
        anode = self.get_half_cell(anode_name)

        voltage = (
            cathode.standard_reduction_potential
            - anode.standard_reduction_potential
        )

        spontaneous = voltage > 0

        return {
            "cathode": cathode.name,
            "anode": anode.name,
            "cathode_reduction_potential_v":
                cathode.standard_reduction_potential,
            "anode_reduction_potential_v":
                anode.standard_reduction_potential,
            "standard_cell_voltage_v": voltage,
            "spontaneous_under_standard_conditions": spontaneous,
            "unit": "V"
        }

    def calculate_nernst_voltage(
        self,
        standard_voltage: float,
        electrons: int,
        reaction_quotient: float
    ) -> float:
        """
        네른스트 방정식.

        E = E° - (RT/nF) ln(Q)

        reaction_quotient는 양수여야 한다.
        """

        if not math.isfinite(standard_voltage):
            raise ValueError("표준 전압이 올바르지 않습니다.")

        if electrons <= 0:
            raise ValueError("전자 수는 양수여야 합니다.")

        if (
            not math.isfinite(reaction_quotient)
            or reaction_quotient <= 0
        ):
            raise ValueError("반응 지수 Q는 양수여야 합니다.")

        correction = (
            GAS_CONSTANT
            * self.temperature
            / (electrons * FARADAY_CONSTANT)
        )

        return (
            standard_voltage
            - correction * math.log(reaction_quotient)
        )

    def calculate_nernst_from_concentrations(
        self,
        standard_voltage: float,
        electrons: int,
        numerator_concentrations: List[float],
        denominator_concentrations: List[float]
    ) -> Dict:
        """
        농도들의 단순 곱으로 반응 지수를 근사한다.

        실제 활동도, 화학량론 계수 및 용액 비이상성은
        자동으로 반영하지 않는다.
        """

        numerator = 1.0
        denominator = 1.0

        for value in numerator_concentrations:
            if not math.isfinite(value) or value <= 0:
                raise ValueError("농도는 양수여야 합니다.")

            numerator *= value

        for value in denominator_concentrations:
            if not math.isfinite(value) or value <= 0:
                raise ValueError("농도는 양수여야 합니다.")

            denominator *= value

        quotient = numerator / denominator

        voltage = self.calculate_nernst_voltage(
            standard_voltage,
            electrons,
            quotient
        )

        return {
            "reaction_quotient": quotient,
            "cell_voltage_v": voltage,
            "temperature_k": self.temperature,
            "model": "ideal_concentration_approximation"
        }

    def calculate_charge(
        self,
        current: float,
        time_seconds: float
    ) -> float:
        """전하량 Q = It."""

        if not math.isfinite(current) or current < 0:
            raise ValueError("전류는 0 이상이어야 합니다.")

        if not math.isfinite(time_seconds) or time_seconds < 0:
            raise ValueError("시간은 0 이상이어야 합니다.")

        return current * time_seconds

    def calculate_electron_moles(
        self,
        charge_coulombs: float
    ) -> float:
        """전하량으로부터 전자의 몰수를 계산한다."""

        if (
            not math.isfinite(charge_coulombs)
            or charge_coulombs < 0
        ):
            raise ValueError("전하량은 0 이상이어야 합니다.")

        return charge_coulombs / FARADAY_CONSTANT

    def calculate_electron_count(
        self,
        charge_coulombs: float
    ) -> float:
        """전하량에 해당하는 전자 개수의 이론적 값."""

        electron_moles = self.calculate_electron_moles(
            charge_coulombs
        )

        avogadro_constant = 6.02214076e23

        return electron_moles * avogadro_constant

    def calculate_theoretical_mass(
        self,
        charge_coulombs: float,
        molar_mass_g_mol: float,
        electrons_per_ion: int
    ) -> float:
        """
        패러데이 법칙.

        m = Q * M / (n * F)

        실제 반응에서의 전류 효율은 100%라고 가정한다.
        """

        if molar_mass_g_mol <= 0:
            raise ValueError("몰질량은 양수여야 합니다.")

        if electrons_per_ion <= 0:
            raise ValueError("전자 수는 양수여야 합니다.")

        if (
            not math.isfinite(charge_coulombs)
            or charge_coulombs < 0
        ):
            raise ValueError("전하량은 0 이상이어야 합니다.")

        return (
            charge_coulombs
            * molar_mass_g_mol
            / (electrons_per_ion * FARADAY_CONSTANT)
        )

    def calculate_theoretical_moles(
        self,
        charge_coulombs: float,
        electrons_per_particle: int
    ) -> float:
        """전하량에 대응하는 생성 또는 소모 물질의 이론적 몰수."""

        if electrons_per_particle <= 0:
            raise ValueError("전자 수는 양수여야 합니다.")

        if (
            not math.isfinite(charge_coulombs)
            or charge_coulombs < 0
        ):
            raise ValueError("전하량은 0 이상이어야 합니다.")

        return (
            charge_coulombs
            / (
                electrons_per_particle
                * FARADAY_CONSTANT
            )
        )

    def calculate_electrical_energy(
        self,
        voltage: float,
        charge_coulombs: float
    ) -> float:
        """전기 에너지 W = VQ."""

        if not math.isfinite(voltage):
            raise ValueError("전압이 올바르지 않습니다.")

        if (
            not math.isfinite(charge_coulombs)
            or charge_coulombs < 0
        ):
            raise ValueError("전하량은 0 이상이어야 합니다.")

        return voltage * charge_coulombs

    def calculate_electrical_power(
        self,
        voltage: float,
        current: float
    ) -> float:
        """전력 P = VI."""

        if not math.isfinite(voltage):
            raise ValueError("전압이 올바르지 않습니다.")

        if not math.isfinite(current) or current < 0:
            raise ValueError("전류는 0 이상이어야 합니다.")

        return voltage * current

    def classify_oxidation_number_change(
        self,
        initial_oxidation_number: float,
        final_oxidation_number: float
    ) -> Dict:
        """
        산화수 변화로 산화와 환원을 구분한다.

        산화수 증가: 산화
        산화수 감소: 환원
        """

        if not all(math.isfinite(v) for v in [
            initial_oxidation_number,
            final_oxidation_number
        ]):
            raise ValueError("산화수는 유한한 숫자여야 합니다.")

        difference = (
            final_oxidation_number
            - initial_oxidation_number
        )

        if difference > 0:
            classification = "oxidation"
        elif difference < 0:
            classification = "reduction"
        else:
            classification = "no_change"

        return {
            "initial_oxidation_number":
                initial_oxidation_number,
            "final_oxidation_number":
                final_oxidation_number,
            "change": difference,
            "classification": classification
        }

    def create_redox_pair(
        self,
        oxidation_reaction: str,
        reduction_reaction: str,
        electrons_transferred: int
    ) -> RedoxPair:
        """산화 및 환원 반쪽 반응 정보를 생성한다."""

        pair = RedoxPair(
            oxidation_reaction=oxidation_reaction,
            reduction_reaction=reduction_reaction,
            electrons_transferred=electrons_transferred
        )

        pair.validate()

        return pair

    def get_constants(self) -> Dict:
        return {
            "faraday_constant_c_per_mol":
                FARADAY_CONSTANT,
            "gas_constant_j_per_mol_k":
                GAS_CONSTANT,
            "temperature_k": self.temperature
        }


def create_default_electrochemistry_engine():
    """교육용 기본 전극 데이터가 등록된 엔진."""

    engine = ElectrochemistryEngine()

    engine.register_half_cell(
        HalfCell(
            name="아연",
            reaction="Zn2+ + 2e- -> Zn",
            standard_reduction_potential=-0.76,
            electrons_transferred=2
        )
    )

    engine.register_half_cell(
        HalfCell(
            name="구리",
            reaction="Cu2+ + 2e- -> Cu",
            standard_reduction_potential=0.34,
            electrons_transferred=2
        )
    )

    engine.register_half_cell(
        HalfCell(
            name="은",
            reaction="Ag+ + e- -> Ag",
            standard_reduction_potential=0.80,
            electrons_transferred=1
        )
    )

    engine.register_half_cell(
        HalfCell(
            name="수소",
            reaction="2H+ + 2e- -> H2",
            standard_reduction_potential=0.00,
            electrons_transferred=2
        )
    )

    return engine
