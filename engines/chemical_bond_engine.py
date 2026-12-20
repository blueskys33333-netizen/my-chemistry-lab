
"""
MY CHEMISTRY LAB
Chemical Bond Engine

화학 결합 분석 엔진
- 공유 결합
- 이온 결합
- 금속 결합
- 결합 차수
- 결합 에너지
- 결합 길이
- 극성 결합
- 결합 에너지 합산
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
import math


@dataclass
class ChemicalBond:
    atom_a: str
    atom_b: str
    bond_type: str
    bond_order: float
    bond_length_pm: Optional[float] = None
    bond_energy_kj_mol: Optional[float] = None
    electronegativity_a: Optional[float] = None
    electronegativity_b: Optional[float] = None

    def to_dict(self) -> Dict:
        return {
            "atom_a": self.atom_a,
            "atom_b": self.atom_b,
            "bond_type": self.bond_type,
            "bond_order": self.bond_order,
            "bond_length_pm": self.bond_length_pm,
            "bond_energy_kj_mol": self.bond_energy_kj_mol,
            "electronegativity_a": self.electronegativity_a,
            "electronegativity_b": self.electronegativity_b
        }


class ChemicalBondEngine:
    """화학 결합의 기본적인 성질을 계산한다."""

    ELECTRONEGATIVITY = {
        "H": 2.20,
        "C": 2.55,
        "N": 3.04,
        "O": 3.44,
        "F": 3.98,
        "P": 2.19,
        "S": 2.58,
        "Cl": 3.16,
        "Br": 2.96,
        "I": 2.66,
        "Na": 0.93,
        "K": 0.82,
        "Mg": 1.31,
        "Ca": 1.00,
        "Al": 1.61,
        "Si": 1.90,
        "Fe": 1.83,
        "Cu": 1.90,
        "Zn": 1.65
    }

    # 대표적인 평균 결합 에너지 (kJ/mol)
    BOND_ENERGIES = {
        ("H", "H", 1): 436,
        ("H", "C", 1): 413,
        ("H", "N", 1): 391,
        ("H", "O", 1): 463,
        ("C", "C", 1): 348,
        ("C", "C", 2): 614,
        ("C", "C", 3): 839,
        ("C", "H", 1): 413,
        ("C", "O", 1): 358,
        ("C", "O", 2): 799,
        ("C", "N", 1): 305,
        ("C", "N", 2): 615,
        ("N", "N", 1): 163,
        ("N", "N", 2): 418,
        ("N", "N", 3): 945,
        ("N", "O", 1): 201,
        ("O", "O", 1): 146,
        ("O", "O", 2): 498,
        ("H", "Cl", 1): 431,
        ("H", "F", 1): 565,
        ("C", "Cl", 1): 338,
        ("C", "F", 1): 485,
        ("S", "O", 2): 523
    }

    # 대표적인 결합 길이 (pm)
    BOND_LENGTHS = {
        ("H", "H", 1): 74,
        ("H", "C", 1): 109,
        ("H", "N", 1): 101,
        ("H", "O", 1): 96,
        ("C", "C", 1): 154,
        ("C", "C", 2): 134,
        ("C", "C", 3): 120,
        ("C", "O", 1): 143,
        ("C", "O", 2): 123,
        ("C", "N", 1): 147,
        ("C", "N", 2): 129,
        ("N", "N", 1): 145,
        ("N", "N", 2): 125,
        ("N", "N", 3): 110,
        ("O", "O", 1): 148,
        ("O", "O", 2): 121,
        ("H", "Cl", 1): 127,
        ("H", "F", 1): 92
    }

    def __init__(self):
        self.bonds: List[ChemicalBond] = []

    @staticmethod
    def _validate_bond_order(order: float) -> float:
        order = float(order)

        if not math.isfinite(order) or order <= 0:
            raise ValueError("결합 차수는 0보다 큰 유한한 숫자여야 합니다.")

        if order > 3:
            raise ValueError("현재 모델은 결합 차수 3 이하만 지원합니다.")

        return order

    @staticmethod
    def _element_pair(a: str, b: str):
        return tuple(sorted((a, b)))

    @staticmethod
    def _order_key(order: float) -> int:
        rounded = round(order)

        if abs(order - rounded) > 1e-9:
            raise ValueError(
                "평균 결합 데이터는 정수 결합 차수만 지원합니다."
            )

        return int(rounded)

    def get_electronegativity(self, element: str) -> float:
        """원소의 전기음성도를 반환한다."""

        if element not in self.ELECTRONEGATIVITY:
            raise ValueError(
                f"{element}의 전기음성도 데이터가 없습니다."
            )

        return self.ELECTRONEGATIVITY[element]

    def calculate_electronegativity_difference(
        self,
        atom_a: str,
        atom_b: str
    ) -> float:
        """두 원자의 전기음성도 차이를 계산한다."""

        a = self.get_electronegativity(atom_a)
        b = self.get_electronegativity(atom_b)

        return abs(a - b)

    def classify_bond(
        self,
        atom_a: str,
        atom_b: str,
        threshold_ionic: float = 1.7,
        threshold_polar: float = 0.4
    ) -> Dict:
        """전기음성도 차이를 이용해 결합을 개념적으로 분류한다."""

        difference = self.calculate_electronegativity_difference(
            atom_a, atom_b
        )

        if difference >= threshold_ionic:
            bond_type = "이온 결합"
            description = "전자 이동에 따른 정전기적 인력이 중요합니다."
        elif difference >= threshold_polar:
            bond_type = "극성 공유 결합"
            description = "전자쌍이 한쪽 원자에 더 강하게 끌립니다."
        else:
            bond_type = "무극성 공유 결합"
            description = "전자쌍이 비교적 균등하게 공유됩니다."

        return {
            "atom_a": atom_a,
            "atom_b": atom_b,
            "electronegativity_difference": round(difference, 3),
            "bond_type": bond_type,
            "description": description
        }

    def estimate_bond_energy(
        self,
        atom_a: str,
        atom_b: str,
        bond_order: float = 1
    ) -> Optional[float]:
        """평균 결합 에너지를 조회한다."""

        order = self._order_key(
            self._validate_bond_order(bond_order)
        )

        pair = self._element_pair(atom_a, atom_b)
        key = (pair[0], pair[1], order)

        return self.BOND_ENERGIES.get(key)

    def estimate_bond_length(
        self,
        atom_a: str,
        atom_b: str,
        bond_order: float = 1
    ) -> Optional[float]:
        """대표적인 결합 길이를 조회한다."""

        order = self._order_key(
            self._validate_bond_order(bond_order)
        )

        pair = self._element_pair(atom_a, atom_b)
        key = (pair[0], pair[1], order)

        return self.BOND_LENGTHS.get(key)

    def create_bond(
        self,
        atom_a: str,
        atom_b: str,
        bond_order: float = 1,
        bond_type: Optional[str] = None
    ) -> ChemicalBond:
        """새로운 결합 정보를 생성하고 저장한다."""

        if not atom_a or not atom_b:
            raise ValueError("원소 기호를 입력해야 합니다.")

        order = self._validate_bond_order(bond_order)

        if bond_type is None:
            classification = self.classify_bond(atom_a, atom_b)
            bond_type = classification["bond_type"]

        energy = self.estimate_bond_energy(
            atom_a, atom_b, order
        )

        length = self.estimate_bond_length(
            atom_a, atom_b, order
        )

        en_a = self.ELECTRONEGATIVITY.get(atom_a)
        en_b = self.ELECTRONEGATIVITY.get(atom_b)

        bond = ChemicalBond(
            atom_a=atom_a,
            atom_b=atom_b,
            bond_type=bond_type,
            bond_order=order,
            bond_length_pm=length,
            bond_energy_kj_mol=energy,
            electronegativity_a=en_a,
            electronegativity_b=en_b
        )

        self.bonds.append(bond)
        return bond

    def calculate_total_bond_energy(
        self,
        bonds: Optional[List[ChemicalBond]] = None
    ) -> Dict:
        """결합 에너지의 합을 계산한다."""

        selected = self.bonds if bonds is None else bonds

        total = 0.0
        known_count = 0
        unknown_count = 0

        for bond in selected:
            if bond.bond_energy_kj_mol is None:
                unknown_count += 1
            else:
                total += bond.bond_energy_kj_mol
                known_count += 1

        return {
            "total_kj_mol": round(total, 3),
            "known_bonds": known_count,
            "unknown_bonds": unknown_count,
            "complete": unknown_count == 0
        }

    def compare_bond_orders(
        self,
        atom_a: str,
        atom_b: str
    ) -> List[Dict]:
        """단일·이중·삼중 결합의 대표값을 비교한다."""

        results = []

        for order in (1, 2, 3):
            energy = self.estimate_bond_energy(
                atom_a, atom_b, order
            )

            length = self.estimate_bond_length(
                atom_a, atom_b, order
            )

            results.append({
                "bond_order": order,
                "bond_energy_kj_mol": energy,
                "bond_length_pm": length
            })

        return results

    def remove_bond(self, index: int) -> bool:
        """저장된 결합을 제거한다."""

        if not isinstance(index, int):
            return False

        if index < 0 or index >= len(self.bonds):
            return False

        self.bonds.pop(index)
        return True

    def clear(self):
        """모든 결합 정보를 초기화한다."""

        self.bonds.clear()

    def get_all_bonds(self) -> List[Dict]:
        """저장된 결합 정보를 반환한다."""

        return [bond.to_dict() for bond in self.bonds]

    def get_summary(self) -> Dict:
        """현재 결합 목록의 요약을 반환한다."""

        type_counts = {}

        for bond in self.bonds:
            type_counts[bond.bond_type] = (
                type_counts.get(bond.bond_type, 0) + 1
            )

        return {
            "bond_count": len(self.bonds),
            "bond_types": type_counts,
            "energy_summary": self.calculate_total_bond_energy()
        }


def create_chemical_bond_engine() -> ChemicalBondEngine:
    """화학 결합 엔진 생성 함수."""

    return ChemicalBondEngine()
