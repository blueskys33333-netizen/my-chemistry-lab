
"""
MY CHEMISTRY LAB
Electrolyte Engine

교육용 전해질 용액 계산 엔진

기능:
- 전해질 해리 계산
- 이온 농도 계산
- 총 이온 농도
- 이온 세기 계산
- 전기 전도도 계산
- 몰 전도도 계산
- 희석 계산
- 이온 물질 수지 확인
- 전해질 용액 기록
"""

from dataclasses import dataclass
from typing import Dict, List
import math


@dataclass
class ElectrolyteIon:
    name: str
    charge: int
    concentration_mol_l: float

    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "charge": self.charge,
            "concentration_mol_l": self.concentration_mol_l
        }


@dataclass
class ElectrolyteSolution:
    name: str
    volume_l: float
    ions: List[ElectrolyteIon]

    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "volume_l": self.volume_l,
            "ions": [
                ion.to_dict() for ion in self.ions
            ]
        }


class ElectrolyteEngine:
    """전해질 용액의 이온 관련 물리화학량을 계산한다."""

    FARADAY_CONSTANT = 96485.33212

    def __init__(self):
        self.solutions: List[ElectrolyteSolution] = []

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
    def _finite(value: float, name: str) -> float:
        value = float(value)

        if not math.isfinite(value):
            raise ValueError(
                f"{name}은 유한한 숫자여야 합니다."
            )

        return value

    def calculate_dissociation(
        self,
        formula: str,
        concentration_mol_l: float,
        ions: List[Dict]
    ) -> Dict:
        """
        전해질 해리 결과를 계산한다.

        ions 예시:
        [
            {"name": "Na+", "charge": 1, "coefficient": 1},
            {"name": "Cl-", "charge": -1, "coefficient": 1}
        ]

        각 이온 농도 = 원래 농도 * 화학양론 계수
        """

        concentration = self._non_negative(
            concentration_mol_l, "초기 농도"
        )

        if not formula:
            raise ValueError("화학식을 입력해야 합니다.")

        if not isinstance(ions, list) or not ions:
            raise ValueError("이온 정보가 필요합니다.")

        results = []
        total_ion_concentration = 0.0
        charge_balance = 0.0

        for item in ions:
            name = str(item.get("name", "")).strip()
            charge = item.get("charge")
            coefficient = item.get("coefficient")

            if not name:
                raise ValueError("이온 이름이 필요합니다.")

            if isinstance(charge, bool) or not isinstance(charge, int):
                raise ValueError("이온 전하는 정수여야 합니다.")

            if charge == 0:
                raise ValueError("이온 전하는 0일 수 없습니다.")

            if (
                isinstance(coefficient, bool)
                or not isinstance(coefficient, int)
                or coefficient < 1
            ):
                raise ValueError("이온 계수는 양의 정수여야 합니다.")

            ion_concentration = concentration * coefficient

            results.append({
                "name": name,
                "charge": charge,
                "coefficient": coefficient,
                "concentration_mol_l": ion_concentration
            })

            total_ion_concentration += ion_concentration
            charge_balance += charge * ion_concentration

        return {
            "formula": formula,
            "initial_concentration_mol_l": concentration,
            "ions": results,
            "total_ion_concentration_mol_l": (
                total_ion_concentration
            ),
            "charge_balance_mol_charge_l": charge_balance,
            "electrically_neutral": math.isclose(
                charge_balance, 0.0, abs_tol=1e-9
            )
        }

    def calculate_ionic_strength(
        self,
        ions: List[Dict]
    ) -> float:
        """
        이온 세기 계산.

        I = 1/2 * sum(c_i * z_i^2)
        """

        if not ions:
            raise ValueError("이온 목록이 비어 있습니다.")

        total = 0.0

        for ion in ions:
            concentration = self._non_negative(
                ion["concentration_mol_l"],
                "이온 농도"
            )

            charge = ion["charge"]

            if isinstance(charge, bool) or not isinstance(charge, int):
                raise ValueError("이온 전하는 정수여야 합니다.")

            total += concentration * charge ** 2

        return 0.5 * total

    def calculate_conductivity(
        self,
        ions: List[Dict],
        ionic_molar_conductivities: Dict[str, float]
    ) -> Dict:
        """
        독립 이온 이동도 근사로 전기 전도도를 계산한다.

        kappa = sum(lambda_i * c_i)

        lambda_i 단위: S m²/mol
        c_i 단위: mol/m³
        """

        if not ions:
            raise ValueError("이온 목록이 비어 있습니다.")

        conductivity = 0.0
        missing = []

        for ion in ions:
            name = ion["name"]

            concentration_mol_l = self._non_negative(
                ion["concentration_mol_l"],
                "이온 농도"
            )

            if name not in ionic_molar_conductivities:
                missing.append(name)
                continue

            molar_conductivity = self._positive(
                ionic_molar_conductivities[name],
                f"{name}의 이온 몰 전도도"
            )

            concentration_mol_m3 = (
                concentration_mol_l * 1000
            )

            conductivity += (
                molar_conductivity
                * concentration_mol_m3
            )

        return {
            "conductivity_s_m": conductivity,
            "conductivity_ms_cm": conductivity * 10,
            "missing_ion_data": missing,
            "complete": len(missing) == 0,
            "model": "독립 이온 기여 근사"
        }

    def calculate_molar_conductivity(
        self,
        conductivity_s_m: float,
        concentration_mol_l: float
    ) -> float:
        """
        몰 전도도 계산.

        Lambda_m = kappa / c
        """

        conductivity = self._non_negative(
            conductivity_s_m, "전기 전도도"
        )

        concentration = self._positive(
            concentration_mol_l, "농도"
        )

        concentration_mol_m3 = concentration * 1000

        return conductivity / concentration_mol_m3

    def calculate_dilution(
        self,
        initial_concentration_mol_l: float,
        initial_volume_l: float,
        final_volume_l: float
    ) -> Dict:
        """C1V1 = C2V2 희석 계산."""

        c1 = self._positive(
            initial_concentration_mol_l, "초기 농도"
        )

        v1 = self._positive(
            initial_volume_l, "초기 부피"
        )

        v2 = self._positive(
            final_volume_l, "최종 부피"
        )

        if v2 < v1:
            raise ValueError(
                "희석에서는 최종 부피가 초기 부피보다 작을 수 없습니다."
            )

        c2 = c1 * v1 / v2

        return {
            "initial_concentration_mol_l": c1,
            "initial_volume_l": v1,
            "final_volume_l": v2,
            "final_concentration_mol_l": c2
        }

    def calculate_ion_amount(
        self,
        concentration_mol_l: float,
        volume_l: float,
        coefficient: int = 1
    ) -> Dict:
        """이온의 몰수와 입자 수를 계산한다."""

        concentration = self._non_negative(
            concentration_mol_l, "농도"
        )

        volume = self._positive(
            volume_l, "부피"
        )

        if (
            isinstance(coefficient, bool)
            or not isinstance(coefficient, int)
            or coefficient < 1
        ):
            raise ValueError("계수는 양의 정수여야 합니다.")

        moles = concentration * volume * coefficient

        return {
            "amount_mol": moles,
            "particle_count": moles * 6.02214076e23
        }

    def calculate_charge_amount(
        self,
        current_a: float,
        time_s: float
    ) -> Dict:
        """전류와 시간으로 이동한 전하량을 계산한다."""

        current = self._non_negative(
            current_a, "전류"
        )

        time = self._non_negative(
            time_s, "시간"
        )

        charge = current * time

        return {
            "charge_coulomb": charge,
            "electron_moles": charge / self.FARADAY_CONSTANT
        }

    def create_solution(
        self,
        name: str,
        volume_l: float,
        ions: List[Dict]
    ) -> ElectrolyteSolution:
        """전해질 용액을 저장한다."""

        if not name:
            raise ValueError("용액 이름을 입력해야 합니다.")

        volume = self._positive(
            volume_l, "용액 부피"
        )

        if not ions:
            raise ValueError("이온 정보가 필요합니다.")

        ion_objects = []

        for item in ions:
            ion_name = str(item["name"]).strip()
            charge = item["charge"]
            concentration = self._non_negative(
                item["concentration_mol_l"],
                "이온 농도"
            )

            if not ion_name:
                raise ValueError("이온 이름이 필요합니다.")

            if isinstance(charge, bool) or not isinstance(charge, int):
                raise ValueError("이온 전하는 정수여야 합니다.")

            ion_objects.append(
                ElectrolyteIon(
                    name=ion_name,
                    charge=charge,
                    concentration_mol_l=concentration
                )
            )

        solution = ElectrolyteSolution(
            name=name,
            volume_l=volume,
            ions=ion_objects
        )

        self.solutions.append(solution)
        return solution

    def get_solutions(self) -> List[Dict]:
        """저장된 용액 목록을 반환한다."""

        return [
            solution.to_dict()
            for solution in self.solutions
        ]

    def get_summary(self) -> Dict:
        """저장된 용액 요약."""

        return {
            "solution_count": len(self.solutions),
            "solution_names": [
                solution.name
                for solution in self.solutions
            ]
        }

    def clear(self):
        """저장된 용액을 초기화한다."""

        self.solutions.clear()


def create_electrolyte_engine():
    """전해질 엔진 생성."""

    return ElectrolyteEngine()
