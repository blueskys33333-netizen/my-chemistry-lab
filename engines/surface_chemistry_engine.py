
"""
MY CHEMISTRY LAB
Surface Chemistry Engine

교육용 표면화학 계산 엔진

기능:
- 표면적과 비표면적
- 단분자층 흡착
- Langmuir 흡착 등온식
- Freundlich 흡착 등온식
- 흡착률과 탈착률
- 표면 점유율
- 촉매 표면의 반응 가능 자리
- 흡착 데이터 기록
"""

from dataclasses import dataclass
from typing import Dict, List
import math


@dataclass
class AdsorptionRecord:
    model: str
    pressure: float
    temperature_k: float
    coverage: float
    adsorbed_amount: float

    def to_dict(self) -> Dict:
        return {
            "model": self.model,
            "pressure": self.pressure,
            "temperature_k": self.temperature_k,
            "coverage": self.coverage,
            "adsorbed_amount": self.adsorbed_amount
        }


class SurfaceChemistryEngine:
    """표면화학 현상을 단순한 수학 모델로 계산한다."""

    GAS_CONSTANT = 8.314462618

    def __init__(self):
        self.records: List[AdsorptionRecord] = []

    @staticmethod
    def _positive(value: float, name: str) -> float:
        value = float(value)

        if not math.isfinite(value) or value <= 0:
            raise ValueError(
                f"{name}은 0보다 큰 유한한 값이어야 합니다."
            )

        return value

    @staticmethod
    def _non_negative(value: float, name: str) -> float:
        value = float(value)

        if not math.isfinite(value) or value < 0:
            raise ValueError(
                f"{name}은 0 이상의 유한한 값이어야 합니다."
            )

        return value

    @staticmethod
    def _clamp_coverage(value: float) -> float:
        return max(0.0, min(1.0, value))

    def calculate_surface_area(
        self,
        length_m: float,
        width_m: float
    ) -> Dict:
        """직사각형 표면의 넓이를 계산한다."""

        length = self._positive(length_m, "길이")
        width = self._positive(width_m, "너비")

        area = length * width

        return {
            "area_m2": area,
            "area_cm2": area * 10000
        }

    def calculate_sphere_surface_area(
        self,
        radius_m: float
    ) -> Dict:
        """구형 입자의 표면적을 계산한다."""

        radius = self._positive(radius_m, "반지름")
        area = 4 * math.pi * radius ** 2
        volume = (4 / 3) * math.pi * radius ** 3

        return {
            "surface_area_m2": area,
            "volume_m3": volume,
            "area_to_volume_ratio_per_m": area / volume
        }

    def calculate_specific_surface_area(
        self,
        surface_area_m2: float,
        mass_kg: float
    ) -> float:
        """질량당 표면적을 계산한다."""

        area = self._positive(surface_area_m2, "표면적")
        mass = self._positive(mass_kg, "질량")

        return area / mass

    def langmuir_adsorption(
        self,
        pressure_pa: float,
        adsorption_constant_per_pa: float,
        maximum_capacity_mol_kg: float
    ) -> Dict:
        """
        Langmuir 흡착 등온식.

        theta = K P / (1 + K P)
        q = qmax * theta
        """

        pressure = self._non_negative(
            pressure_pa, "압력"
        )

        constant = self._positive(
            adsorption_constant_per_pa,
            "흡착 평형 상수"
        )

        capacity = self._positive(
            maximum_capacity_mol_kg,
            "최대 흡착량"
        )

        kp = constant * pressure
        coverage = kp / (1 + kp)
        amount = capacity * coverage

        return {
            "model": "Langmuir",
            "coverage": coverage,
            "adsorbed_amount_mol_kg": amount,
            "maximum_capacity_mol_kg": capacity,
            "pressure_pa": pressure
        }

    def freundlich_adsorption(
        self,
        concentration_mol_l: float,
        adsorption_constant: float,
        exponent: float
    ) -> Dict:
        """
        Freundlich 흡착 등온식.

        q = K * C^(1/n)
        """

        concentration = self._positive(
            concentration_mol_l, "농도"
        )

        constant = self._positive(
            adsorption_constant, "흡착 상수"
        )

        n = self._positive(
            exponent, "지수 n"
        )

        amount = constant * concentration ** (1 / n)

        return {
            "model": "Freundlich",
            "concentration_mol_l": concentration,
            "adsorbed_amount": amount,
            "adsorption_constant": constant,
            "exponent": n
        }

    def calculate_coverage(
        self,
        adsorbed_amount: float,
        maximum_capacity: float
    ) -> Dict:
        """최대 흡착량 대비 표면 점유율을 계산한다."""

        amount = self._non_negative(
            adsorbed_amount, "흡착량"
        )

        capacity = self._positive(
            maximum_capacity, "최대 흡착량"
        )

        if amount > capacity:
            raise ValueError(
                "흡착량은 최대 흡착량을 초과할 수 없습니다."
            )

        coverage = amount / capacity

        return {
            "coverage": coverage,
            "coverage_percent": coverage * 100,
            "unoccupied_fraction": 1 - coverage
        }

    def calculate_adsorption_rate(
        self,
        adsorption_rate_constant: float,
        gas_pressure_pa: float,
        vacant_fraction: float
    ) -> Dict:
        """
        흡착 속도 단순 근사.

        rate = ka * P * (1 - theta)
        """

        ka = self._non_negative(
            adsorption_rate_constant, "흡착 속도 상수"
        )

        pressure = self._non_negative(
            gas_pressure_pa, "압력"
        )

        vacant = self._non_negative(
            vacant_fraction, "빈 표면 비율"
        )

        if vacant > 1:
            raise ValueError("빈 표면 비율은 0~1이어야 합니다.")

        rate = ka * pressure * vacant

        return {
            "adsorption_rate": rate,
            "pressure_pa": pressure,
            "vacant_fraction": vacant
        }

    def calculate_desorption_rate(
        self,
        desorption_rate_constant: float,
        coverage: float
    ) -> Dict:
        """
        탈착 속도 단순 근사.

        rate = kd * theta
        """

        kd = self._non_negative(
            desorption_rate_constant, "탈착 속도 상수"
        )

        theta = self._non_negative(
            coverage, "점유율"
        )

        if theta > 1:
            raise ValueError("점유율은 0~1이어야 합니다.")

        rate = kd * theta

        return {
            "desorption_rate": rate,
            "coverage": theta
        }

    def calculate_temperature_adjusted_constant(
        self,
        reference_constant: float,
        activation_energy_j_mol: float,
        reference_temperature_k: float,
        temperature_k: float
    ) -> float:
        """
        Arrhenius 형태로 속도 상수의 온도 의존성을 근사한다.

        k2/k1 = exp[-Ea/R * (1/T2 - 1/T1)]
        """

        k1 = self._positive(
            reference_constant, "기준 상수"
        )

        ea = self._non_negative(
            activation_energy_j_mol, "활성화 에너지"
        )

        t1 = self._positive(
            reference_temperature_k, "기준 온도"
        )

        t2 = self._positive(
            temperature_k, "온도"
        )

        exponent = (
            -ea / self.GAS_CONSTANT
            * (1 / t2 - 1 / t1)
        )

        # 수치 폭주 방지
        exponent = max(-700, min(700, exponent))

        return k1 * math.exp(exponent)

    def calculate_catalyst_site_usage(
        self,
        total_sites_mol: float,
        occupied_sites_mol: float
    ) -> Dict:
        """촉매 표면의 활성 자리 점유 상태를 계산한다."""

        total = self._positive(
            total_sites_mol, "전체 활성 자리"
        )

        occupied = self._non_negative(
            occupied_sites_mol, "점유된 활성 자리"
        )

        if occupied > total:
            raise ValueError(
                "점유된 활성 자리는 전체 활성 자리를 초과할 수 없습니다."
            )

        vacant = total - occupied

        return {
            "total_sites_mol": total,
            "occupied_sites_mol": occupied,
            "vacant_sites_mol": vacant,
            "coverage": occupied / total,
            "vacant_fraction": vacant / total
        }

    def record_langmuir_result(
        self,
        pressure_pa: float,
        temperature_k: float,
        result: Dict
    ) -> AdsorptionRecord:
        """Langmuir 계산 결과를 기록한다."""

        pressure = self._non_negative(
            pressure_pa, "압력"
        )

        temperature = self._positive(
            temperature_k, "온도"
        )

        coverage = self._non_negative(
            result["coverage"], "점유율"
        )

        amount = self._non_negative(
            result["adsorbed_amount_mol_kg"], "흡착량"
        )

        if coverage > 1:
            raise ValueError("점유율은 0~1이어야 합니다.")

        record = AdsorptionRecord(
            model="Langmuir",
            pressure=pressure,
            temperature_k=temperature,
            coverage=coverage,
            adsorbed_amount=amount
        )

        self.records.append(record)
        return record

    def get_records(self) -> List[Dict]:
        """흡착 기록을 반환한다."""

        return [
            record.to_dict()
            for record in self.records
        ]

    def get_summary(self) -> Dict:
        """흡착 기록 요약."""

        if not self.records:
            return {
                "record_count": 0,
                "average_coverage": None,
                "maximum_adsorbed_amount": None
            }

        coverages = [
            record.coverage for record in self.records
        ]

        amounts = [
            record.adsorbed_amount for record in self.records
        ]

        return {
            "record_count": len(self.records),
            "average_coverage": sum(coverages) / len(coverages),
            "maximum_adsorbed_amount": max(amounts)
        }

    def clear(self):
        """흡착 기록을 초기화한다."""

        self.records.clear()


def create_surface_chemistry_engine():
    """표면화학 엔진 생성."""

    return SurfaceChemistryEngine()
