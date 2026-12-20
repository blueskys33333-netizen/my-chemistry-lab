
"""
MY CHEMISTRY LAB
Molecular Interaction Engine

분자 사이의 상호작용을 계산하는 교육용 엔진
- 반데르발스 상호작용
- 런던 분산력 근사
- 쌍극자-쌍극자 상호작용
- 수소 결합
- 쿨롱 상호작용
- 퍼텐셜 에너지
- 분자 사이 힘
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
import math


@dataclass
class MoleculeInteraction:
    molecule_a: str
    molecule_b: str
    interaction_type: str
    distance_nm: float
    energy_kj_mol: float
    force_n: float
    description: str

    def to_dict(self) -> Dict:
        return {
            "molecule_a": self.molecule_a,
            "molecule_b": self.molecule_b,
            "interaction_type": self.interaction_type,
            "distance_nm": self.distance_nm,
            "energy_kj_mol": self.energy_kj_mol,
            "force_n": self.force_n,
            "description": self.description
        }


class MolecularInteractionEngine:
    """
    분자 간 상호작용을 근사적으로 계산한다.

    주의:
    실제 분자 간 힘은 분자 구조, 방향, 전자 분포,
    온도 및 주변 환경에 따라 달라진다.
    """

    AVOGADRO = 6.02214076e23
    BOLTZMANN = 1.380649e-23
    COULOMB_CONSTANT = 8.9875517923e9

    def __init__(self):
        self.interactions: List[MoleculeInteraction] = []

    @staticmethod
    def _validate_positive(value: float, name: str) -> float:
        value = float(value)

        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name}은 0보다 큰 유한한 값이어야 합니다.")

        return value

    @staticmethod
    def _validate_finite(value: float, name: str) -> float:
        value = float(value)

        if not math.isfinite(value):
            raise ValueError(f"{name}은 유한한 숫자여야 합니다.")

        return value

    def lennard_jones_energy(
        self,
        distance_nm: float,
        epsilon_kj_mol: float,
        sigma_nm: float
    ) -> Dict:
        """
        Lennard-Jones 12-6 퍼텐셜.

        U(r) = 4ε[(σ/r)^12 - (σ/r)^6]
        """

        r = self._validate_positive(distance_nm, "거리")
        epsilon = self._validate_positive(
            epsilon_kj_mol, "에너지 매개변수"
        )
        sigma = self._validate_positive(sigma_nm, "크기 매개변수")

        ratio = sigma / r

        # 지나치게 큰 수가 계산되는 상황 방지
        if ratio > 1e10:
            raise ValueError("입력 거리로 계산하기 어려운 값입니다.")

        ratio6 = ratio ** 6
        ratio12 = ratio6 ** 2

        energy = 4 * epsilon * (ratio12 - ratio6)

        return {
            "energy_kj_mol": energy,
            "energy_j_molecule": (
                energy * 1000 / self.AVOGADRO
            ),
            "distance_nm": r,
            "epsilon_kj_mol": epsilon,
            "sigma_nm": sigma
        }

    def lennard_jones_force(
        self,
        distance_nm: float,
        epsilon_kj_mol: float,
        sigma_nm: float
    ) -> Dict:
        """
        Lennard-Jones 퍼텐셜의 거리 방향 힘.

        F(r) = -dU/dr

        반환 힘은 두 입자 사이 거리의 증가 방향을
        양수로 정의한 부호 규약을 사용한다.
        """

        r = self._validate_positive(distance_nm, "거리")
        epsilon = self._validate_positive(
            epsilon_kj_mol, "에너지 매개변수"
        )
        sigma = self._validate_positive(sigma_nm, "크기 매개변수")

        ratio = sigma / r

        if ratio > 1e10:
            raise ValueError("입력 거리로 계산하기 어려운 값입니다.")

        ratio6 = ratio ** 6
        ratio12 = ratio6 ** 2

        # kJ/mol/nm -> J/molecule/m
        force_kj_mol_nm = (
            24 * epsilon / r * (2 * ratio12 - ratio6)
        )

        force_n = (
            force_kj_mol_nm * 1000
            / self.AVOGADRO
            * 1e9
        )

        return {
            "force_n": force_n,
            "force_kj_mol_nm": force_kj_mol_nm,
            "distance_nm": r
        }

    def london_dispersion_energy(
        self,
        distance_nm: float,
        epsilon_kj_mol: float,
        sigma_nm: float
    ) -> Dict:
        """런던 분산력을 포함한 단순 LJ 근사."""

        result = self.lennard_jones_energy(
            distance_nm,
            epsilon_kj_mol,
            sigma_nm
        )

        result["interaction_type"] = "런던 분산력 포함 LJ 근사"
        return result

    def dipole_dipole_energy(
        self,
        distance_nm: float,
        dipole_a_debye: float,
        dipole_b_debye: float,
        angle_factor: float = 1.0
    ) -> Dict:
        """
        쌍극자-쌍극자 상호작용의 단순 근사.

        각도 효과는 사용자가 제공한 angle_factor로 표현한다.
        """

        r = self._validate_positive(distance_nm, "거리")

        mu_a = self._validate_finite(
            dipole_a_debye, "쌍극자 모멘트 A"
        )
        mu_b = self._validate_finite(
            dipole_b_debye, "쌍극자 모멘트 B"
        )

        angle = self._validate_finite(
            angle_factor, "각도 계수"
        )

        if mu_a < 0 or mu_b < 0:
            raise ValueError("쌍극자 모멘트는 음수일 수 없습니다.")

        # 1 Debye = 3.33564 × 10^-30 C m
        debye = 3.33564e-30

        mu_a_si = mu_a * debye
        mu_b_si = mu_b * debye
        r_si = r * 1e-9

        energy_j = (
            self.COULOMB_CONSTANT
            * mu_a_si
            * mu_b_si
            * angle
            / (r_si ** 3)
        )

        energy_kj_mol = (
            energy_j * self.AVOGADRO / 1000
        )

        return {
            "energy_kj_mol": energy_kj_mol,
            "energy_j_molecule": energy_j,
            "distance_nm": r,
            "angle_factor": angle
        }

    def hydrogen_bond_estimate(
        self,
        donor: str,
        acceptor: str,
        distance_nm: float,
        ideal_energy_kj_mol: float = 20.0
    ) -> Dict:
        """
        수소 결합의 교육용 근사.

        실제 수소 결합 에너지는 구조와 방향에 크게 의존한다.
        """

        r = self._validate_positive(distance_nm, "거리")
        energy = self._validate_positive(
            ideal_energy_kj_mol, "기준 에너지"
        )

        if not donor or not acceptor:
            raise ValueError("주개와 받개를 입력해야 합니다.")

        # 기준 거리 0.30 nm를 이용한 간단한 거리 감쇠
        reference_distance = 0.30
        distance_factor = (
            reference_distance / r
        ) ** 6

        estimated_energy = -energy * distance_factor

        return {
            "donor": donor,
            "acceptor": acceptor,
            "distance_nm": r,
            "energy_kj_mol": estimated_energy,
            "description": (
                "수소 결합의 거리 의존성을 단순화한 교육용 추정값"
            )
        }

    def coulomb_energy(
        self,
        charge_a_e: float,
        charge_b_e: float,
        distance_nm: float,
        relative_permittivity: float = 1.0
    ) -> Dict:
        """두 점전하 사이의 쿨롱 퍼텐셜 에너지."""

        r = self._validate_positive(distance_nm, "거리")
        dielectric = self._validate_positive(
            relative_permittivity, "상대 유전율"
        )

        qa = self._validate_finite(charge_a_e, "전하 A")
        qb = self._validate_finite(charge_b_e, "전하 B")

        elementary_charge = 1.602176634e-19

        energy_j = (
            self.COULOMB_CONSTANT
            * (qa * elementary_charge)
            * (qb * elementary_charge)
            / (dielectric * r * 1e-9)
        )

        energy_kj_mol = (
            energy_j * self.AVOGADRO / 1000
        )

        return {
            "energy_j_molecule": energy_j,
            "energy_kj_mol": energy_kj_mol,
            "attraction": energy_j < 0,
            "repulsion": energy_j > 0
        }

    def calculate_thermal_energy(
        self,
        temperature_k: float
    ) -> Dict:
        """온도에 따른 분자당 및 몰당 열에너지 규모."""

        temperature = self._validate_positive(
            temperature_k, "온도"
        )

        energy_j = self.BOLTZMANN * temperature
        energy_kj_mol = (
            energy_j * self.AVOGADRO / 1000
        )

        return {
            "temperature_k": temperature,
            "energy_j_molecule": energy_j,
            "energy_kj_mol": energy_kj_mol
        }

    def compare_interaction_to_thermal_energy(
        self,
        interaction_energy_kj_mol: float,
        temperature_k: float
    ) -> Dict:
        """상호작용 에너지와 열에너지 규모를 비교한다."""

        energy = abs(
            self._validate_finite(
                interaction_energy_kj_mol,
                "상호작용 에너지"
            )
        )

        thermal = self.calculate_thermal_energy(
            temperature_k
        )

        thermal_energy = thermal["energy_kj_mol"]

        ratio = (
            energy / thermal_energy
            if thermal_energy > 0 else None
        )

        return {
            "interaction_energy_kj_mol": energy,
            "thermal_energy_kj_mol": thermal_energy,
            "energy_ratio": ratio,
            "interpretation": (
                "상호작용 에너지가 열에너지보다 큰 규모입니다."
                if ratio is not None and ratio > 1
                else "열에너지와 비교해 상호작용이 약한 규모입니다."
            )
        }

    def record_interaction(
        self,
        molecule_a: str,
        molecule_b: str,
        interaction_type: str,
        distance_nm: float,
        energy_kj_mol: float,
        force_n: float = 0.0,
        description: str = ""
    ) -> MoleculeInteraction:
        """계산한 상호작용을 기록한다."""

        if not molecule_a or not molecule_b:
            raise ValueError("분자 이름을 입력해야 합니다.")

        distance = self._validate_positive(
            distance_nm, "거리"
        )
        energy = self._validate_finite(
            energy_kj_mol, "에너지"
        )
        force = self._validate_finite(
            force_n, "힘"
        )

        interaction = MoleculeInteraction(
            molecule_a=molecule_a,
            molecule_b=molecule_b,
            interaction_type=interaction_type,
            distance_nm=distance,
            energy_kj_mol=energy,
            force_n=force,
            description=description
        )

        self.interactions.append(interaction)
        return interaction

    def get_interactions(self) -> List[Dict]:
        """기록된 모든 상호작용을 반환한다."""

        return [
            item.to_dict()
            for item in self.interactions
        ]

    def calculate_recorded_energy(self) -> Dict:
        """기록된 상호작용 에너지를 합산한다."""

        total = sum(
            item.energy_kj_mol
            for item in self.interactions
        )

        return {
            "interaction_count": len(self.interactions),
            "total_energy_kj_mol": total
        }

    def clear(self):
        """기록된 상호작용을 초기화한다."""

        self.interactions.clear()


def create_molecular_interaction_engine():
    """분자 상호작용 엔진 생성."""

    return MolecularInteractionEngine()
