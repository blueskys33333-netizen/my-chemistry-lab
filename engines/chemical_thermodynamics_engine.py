
"""
MY CHEMISTRY LAB
Chemical Thermodynamics Engine

화학 반응의 열역학적 성질을 계산하는 교육용 엔진.

기능:
- 깁스 자유에너지 계산
- 엔탈피와 엔트로피 관계
- 온도에 따른 자발성 분석
- 평형상수와 깁스 자유에너지 관계
- 반응의 온도별 변화
- 반응 열역학 데이터 저장
"""

from dataclasses import dataclass
from typing import Dict, List
import math


@dataclass
class ThermodynamicReaction:
    name: str
    enthalpy_kj_mol: float
    entropy_j_mol_k: float
    temperature_k: float

    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "enthalpy_kj_mol": self.enthalpy_kj_mol,
            "entropy_j_mol_k": self.entropy_j_mol_k,
            "temperature_k": self.temperature_k
        }


class ChemicalThermodynamicsEngine:
    """
    화학 반응의 열역학적 성질을 분석한다.

    입력 데이터는 반응식 전체에 대한
    표준 반응 엔탈피와 엔트로피라고 가정한다.
    """

    R = 8.314462618
    STANDARD_PRESSURE_PA = 100000.0

    def __init__(self):
        self.reactions: List[ThermodynamicReaction] = []

    @staticmethod
    def _finite(value, name):
        value = float(value)

        if not math.isfinite(value):
            raise ValueError(
                f"{name}은 유한한 숫자여야 합니다."
            )

        return value

    @staticmethod
    def _positive(value, name):
        value = float(value)

        if not math.isfinite(value) or value <= 0:
            raise ValueError(
                f"{name}은 0보다 커야 합니다."
            )

        return value

    def calculate_gibbs_free_energy(
        self,
        enthalpy_kj_mol: float,
        entropy_j_mol_k: float,
        temperature_k: float
    ) -> Dict:
        """
        ΔG = ΔH - TΔS

        엔탈피: kJ/mol
        엔트로피: J/(mol·K)
        온도: K
        """

        enthalpy = self._finite(
            enthalpy_kj_mol, "엔탈피"
        )

        entropy = self._finite(
            entropy_j_mol_k, "엔트로피"
        )

        temperature = self._positive(
            temperature_k, "온도"
        )

        entropy_kj = entropy / 1000

        gibbs = (
            enthalpy
            - temperature * entropy_kj
        )

        if gibbs < -1e-9:
            spontaneity = "열역학적으로 자발적인 방향"
        elif gibbs > 1e-9:
            spontaneity = "정방향은 비자발적"
        else:
            spontaneity = "평형에 가까운 상태"

        return {
            "enthalpy_kj_mol": enthalpy,
            "entropy_j_mol_k": entropy,
            "temperature_k": temperature,
            "gibbs_free_energy_kj_mol": gibbs,
            "spontaneity": spontaneity
        }

    def calculate_equilibrium_constant(
        self,
        gibbs_kj_mol: float,
        temperature_k: float
    ) -> Dict:
        """
        ΔG° = -RT ln(K)

        ln(K) = -ΔG° / RT
        """

        gibbs = self._finite(
            gibbs_kj_mol, "깁스 자유에너지"
        )

        temperature = self._positive(
            temperature_k, "온도"
        )

        gibbs_j = gibbs * 1000

        ln_k = -gibbs_j / (
            self.R * temperature
        )

        # 매우 큰 값에서 overflow를 방지한다.
        if ln_k > 700:
            equilibrium_constant = None
            status = "매우 큰 평형상수"
        elif ln_k < -700:
            equilibrium_constant = 0.0
            status = "매우 작은 평형상수"
        else:
            equilibrium_constant = math.exp(ln_k)
            status = "계산 완료"

        return {
            "gibbs_kj_mol": gibbs,
            "temperature_k": temperature,
            "ln_k": ln_k,
            "equilibrium_constant": equilibrium_constant,
            "status": status
        }

    def calculate_gibbs_from_equilibrium(
        self,
        equilibrium_constant: float,
        temperature_k: float
    ) -> Dict:
        """평형상수로 표준 깁스 자유에너지를 계산한다."""

        k = self._positive(
            equilibrium_constant, "평형상수"
        )

        temperature = self._positive(
            temperature_k, "온도"
        )

        gibbs_j = (
            -self.R
            * temperature
            * math.log(k)
        )

        return {
            "equilibrium_constant": k,
            "temperature_k": temperature,
            "gibbs_free_energy_kj_mol": gibbs_j / 1000
        }

    def calculate_temperature_effect(
        self,
        enthalpy_kj_mol: float,
        entropy_j_mol_k: float,
        temperatures_k: List[float]
    ) -> List[Dict]:
        """여러 온도에서 깁스 자유에너지를 비교한다."""

        if not temperatures_k:
            raise ValueError("온도 목록이 필요합니다.")

        results = []

        for temperature in temperatures_k:
            result = self.calculate_gibbs_free_energy(
                enthalpy_kj_mol,
                entropy_j_mol_k,
                temperature
            )

            results.append(result)

        return results

    def calculate_transition_temperature(
        self,
        enthalpy_kj_mol: float,
        entropy_j_mol_k: float
    ) -> Dict:
        """
        ΔG = 0인 온도 계산.

        T = ΔH / ΔS

        엔탈피와 엔트로피의 부호가 같고
        엔트로피가 0이 아닐 때 의미가 있다.
        """

        enthalpy = self._finite(
            enthalpy_kj_mol, "엔탈피"
        )

        entropy = self._finite(
            entropy_j_mol_k, "엔트로피"
        )

        if abs(entropy) < 1e-15:
            return {
                "transition_temperature_k": None,
                "message": "엔트로피가 0이므로 계산할 수 없습니다."
            }

        temperature = (
            enthalpy * 1000 / entropy
        )

        if temperature <= 0:
            return {
                "transition_temperature_k": None,
                "message": "양의 절대온도에서 전이 온도가 존재하지 않습니다."
            }

        return {
            "transition_temperature_k": temperature,
            "message": "ΔG가 0이 되는 이론적 온도"
        }

    def calculate_reaction_quotient_gibbs(
        self,
        standard_gibbs_kj_mol: float,
        reaction_quotient: float,
        temperature_k: float
    ) -> Dict:
        """
        ΔG = ΔG° + RT ln(Q)

        Q는 무차원 반응지수로 입력한다.
        """

        standard_gibbs = self._finite(
            standard_gibbs_kj_mol,
            "표준 깁스 자유에너지"
        )

        q = self._positive(
            reaction_quotient,
            "반응지수"
        )

        temperature = self._positive(
            temperature_k, "온도"
        )

        correction_j = (
            self.R
            * temperature
            * math.log(q)
        )

        gibbs = (
            standard_gibbs
            + correction_j / 1000
        )

        return {
            "standard_gibbs_kj_mol": standard_gibbs,
            "reaction_quotient": q,
            "temperature_k": temperature,
            "gibbs_free_energy_kj_mol": gibbs
        }

    def analyze_reaction(
        self,
        name: str,
        enthalpy_kj_mol: float,
        entropy_j_mol_k: float,
        temperature_k: float
    ) -> Dict:
        """반응의 주요 열역학 성질을 한 번에 분석한다."""

        gibbs = self.calculate_gibbs_free_energy(
            enthalpy_kj_mol,
            entropy_j_mol_k,
            temperature_k
        )

        equilibrium = self.calculate_equilibrium_constant(
            gibbs["gibbs_free_energy_kj_mol"],
            temperature_k
        )

        transition = self.calculate_transition_temperature(
            enthalpy_kj_mol,
            entropy_j_mol_k
        )

        return {
            "reaction_name": name,
            "thermodynamics": gibbs,
            "equilibrium": equilibrium,
            "transition": transition
        }

    def save_reaction(
        self,
        name: str,
        enthalpy_kj_mol: float,
        entropy_j_mol_k: float,
        temperature_k: float
    ) -> ThermodynamicReaction:
        """열역학 반응 데이터를 저장한다."""

        if not name or not name.strip():
            raise ValueError("반응 이름이 필요합니다.")

        enthalpy = self._finite(
            enthalpy_kj_mol, "엔탈피"
        )

        entropy = self._finite(
            entropy_j_mol_k, "엔트로피"
        )

        temperature = self._positive(
            temperature_k, "온도"
        )

        reaction = ThermodynamicReaction(
            name=name.strip(),
            enthalpy_kj_mol=enthalpy,
            entropy_j_mol_k=entropy,
            temperature_k=temperature
        )

        self.reactions.append(reaction)

        return reaction

    def get_reactions(self) -> List[Dict]:
        """저장된 반응 목록."""

        return [
            reaction.to_dict()
            for reaction in self.reactions
        ]

    def clear(self):
        """저장된 반응 데이터 초기화."""

        self.reactions.clear()


def create_chemical_thermodynamics_engine():
    return ChemicalThermodynamicsEngine()
