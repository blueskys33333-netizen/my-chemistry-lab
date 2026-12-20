
"""
MY CHEMISTRY LAB
Chemical Properties Engine

화학 물질의 물리적·화학적 물성 계산 및 관리.

지원 기능:
- 화학식 파싱
- 몰질량 계산
- 원소별 질량 백분율
- 밀도, 질량, 부피 계산
- 비열과 열용량
- 온도에 따른 상태 판정
- 물질 정보 비교

주의:
교육용 물성 계산 엔진이며 모든 화학식과 물질을
자동으로 인식하는 전문 화학 데이터베이스는 아니다.
"""

from dataclasses import dataclass, asdict
from typing import Dict, List, Optional
import re
import math


ATOMIC_MASSES = {
    "H": 1.008,
    "He": 4.002602,
    "Li": 6.94,
    "Be": 9.012183,
    "B": 10.81,
    "C": 12.011,
    "N": 14.007,
    "O": 15.999,
    "F": 18.998403,
    "Ne": 20.1797,
    "Na": 22.989769,
    "Mg": 24.305,
    "Al": 26.981538,
    "Si": 28.085,
    "P": 30.973762,
    "S": 32.06,
    "Cl": 35.45,
    "Ar": 39.948,
    "K": 39.0983,
    "Ca": 40.078,
    "Fe": 55.845,
    "Cu": 63.546,
    "Zn": 65.38,
    "Ag": 107.8682,
    "I": 126.90447,
    "Ba": 137.327,
    "Au": 196.96657,
    "Hg": 200.592,
    "Pb": 207.2
}


@dataclass
class ChemicalProperties:
    name: str
    formula: str

    density: Optional[float] = None
    melting_point: Optional[float] = None
    boiling_point: Optional[float] = None

    solid_specific_heat: Optional[float] = None
    liquid_specific_heat: Optional[float] = None
    gas_specific_heat: Optional[float] = None

    state_at_25c: Optional[str] = None
    description: str = ""

    density_unit: str = "kg/m3"
    temperature_unit: str = "C"
    specific_heat_unit: str = "J/(kg*K)"


class FormulaParser:
    """간단한 화학식 파서."""

    def __init__(self, atomic_masses=None):
        self.atomic_masses = atomic_masses or ATOMIC_MASSES

    def parse(self, formula: str) -> Dict[str, int]:
        if not formula or not isinstance(formula, str):
            raise ValueError("화학식이 비어 있습니다.")

        formula = formula.strip()

        if not formula:
            raise ValueError("화학식을 입력해 주세요.")

        if any(char in formula for char in ".·"):
            raise ValueError("수화물 표기와 복합 화학식은 지원하지 않습니다.")

        if not re.fullmatch(r"[A-Za-z0-9()]+", formula):
            raise ValueError("지원하지 않는 화학식 문자입니다.")

        tokens = re.findall(r"[A-Z][a-z]?|[0-9]+|[()]", formula)

        if "".join(tokens) != formula:
            raise ValueError("화학식 형식이 올바르지 않습니다.")

        index = 0

        def parse_group(nested=False):
            nonlocal index

            counts = {}

            while index < len(tokens):
                token = tokens[index]

                if token == ")":
                    if not nested:
                        raise ValueError("닫는 괄호가 올바르지 않습니다.")

                    index += 1
                    return counts

                if token == "(":
                    index += 1
                    inner = parse_group(nested=True)

                    multiplier = 1

                    if index < len(tokens) and tokens[index].isdigit():
                        multiplier = int(tokens[index])
                        index += 1

                    if multiplier <= 0:
                        raise ValueError("원자 개수는 양수여야 합니다.")

                    for element, count in inner.items():
                        counts[element] = (
                            counts.get(element, 0)
                            + count * multiplier
                        )

                    continue

                if token.isdigit():
                    raise ValueError("원소 기호 뒤에 숫자를 입력해야 합니다.")

                element = token

                if element not in self.atomic_masses:
                    raise ValueError(
                        f"등록되지 않은 원소입니다: {element}"
                    )

                index += 1
                count = 1

                if index < len(tokens) and tokens[index].isdigit():
                    count = int(tokens[index])
                    index += 1

                if count <= 0:
                    raise ValueError("원자 개수는 양수여야 합니다.")

                counts[element] = counts.get(element, 0) + count

            if nested:
                raise ValueError("닫는 괄호가 없습니다.")

            return counts

        result = parse_group()

        if index != len(tokens):
            raise ValueError("화학식을 완전히 해석하지 못했습니다.")

        if not result:
            raise ValueError("화학식에 원소가 없습니다.")

        return result

    def calculate_molar_mass(self, formula: str) -> float:
        composition = self.parse(formula)

        return sum(
            self.atomic_masses[element] * count
            for element, count in composition.items()
        )

    def calculate_mass_percentages(self, formula: str) -> Dict:
        composition = self.parse(formula)
        total_mass = self.calculate_molar_mass(formula)

        result = {}

        for element, count in composition.items():
            element_mass = self.atomic_masses[element] * count

            result[element] = (
                element_mass / total_mass * 100
            )

        return result


class ChemicalPropertiesEngine:

    def __init__(self):
        self.parser = FormulaParser()
        self.materials = {}

    def register_material(self, material: ChemicalProperties):
        if not material.name:
            raise ValueError("물질 이름이 필요합니다.")

        if material.density is not None and material.density <= 0:
            raise ValueError("밀도는 양수여야 합니다.")

        if material.melting_point is not None:
            if not math.isfinite(material.melting_point):
                raise ValueError("녹는점이 올바르지 않습니다.")

        if material.boiling_point is not None:
            if not math.isfinite(material.boiling_point):
                raise ValueError("끓는점이 올바르지 않습니다.")

        if (
            material.melting_point is not None
            and material.boiling_point is not None
            and material.melting_point >= material.boiling_point
        ):
            raise ValueError("녹는점은 끓는점보다 낮아야 합니다.")

        self.parser.parse(material.formula)

        self.materials[material.name] = material

    def remove_material(self, name: str):
        if name not in self.materials:
            raise KeyError("등록된 물질이 아닙니다.")

        del self.materials[name]

    def get_material(self, name: str) -> ChemicalProperties:
        if name not in self.materials:
            raise KeyError(f"물질을 찾을 수 없습니다: {name}")

        return self.materials[name]

    def list_materials(self) -> List[Dict]:
        return [
            asdict(material)
            for material in self.materials.values()
        ]

    def calculate_molar_mass(self, formula: str) -> float:
        return self.parser.calculate_molar_mass(formula)

    def get_composition(self, formula: str) -> Dict:
        return self.parser.parse(formula)

    def calculate_mass_percentages(self, formula: str) -> Dict:
        return self.parser.calculate_mass_percentages(formula)

    def calculate_mass(
        self,
        density: float,
        volume_m3: float
    ) -> float:

        if density <= 0 or volume_m3 < 0:
            raise ValueError("밀도는 양수, 부피는 0 이상이어야 합니다.")

        return density * volume_m3

    def calculate_volume(
        self,
        mass_kg: float,
        density: float
    ) -> float:

        if mass_kg < 0 or density <= 0:
            raise ValueError("질량은 0 이상, 밀도는 양수여야 합니다.")

        return mass_kg / density

    def calculate_density(
        self,
        mass_kg: float,
        volume_m3: float
    ) -> float:

        if mass_kg < 0 or volume_m3 <= 0:
            raise ValueError("질량은 0 이상, 부피는 양수여야 합니다.")

        return mass_kg / volume_m3

    def calculate_heat_capacity(
        self,
        mass_kg: float,
        specific_heat: float
    ) -> float:

        if mass_kg <= 0 or specific_heat <= 0:
            raise ValueError("질량과 비열은 양수여야 합니다.")

        return mass_kg * specific_heat

    def calculate_heat_energy(
        self,
        mass_kg: float,
        specific_heat: float,
        initial_temperature: float,
        final_temperature: float
    ) -> float:

        if mass_kg <= 0 or specific_heat <= 0:
            raise ValueError("질량과 비열은 양수여야 합니다.")

        if not all(math.isfinite(v) for v in [
            initial_temperature,
            final_temperature
        ]):
            raise ValueError("온도는 유한한 숫자여야 합니다.")

        return (
            mass_kg
            * specific_heat
            * (final_temperature - initial_temperature)
        )

    def determine_phase(
        self,
        name: str,
        temperature_c: float
    ) -> str:

        material = self.get_material(name)

        if not math.isfinite(temperature_c):
            raise ValueError("온도가 올바르지 않습니다.")

        melting = material.melting_point
        boiling = material.boiling_point

        if melting is None or boiling is None:
            return "unknown"

        if temperature_c < melting:
            return "solid"

        if temperature_c == melting:
            return "solid_liquid"

        if temperature_c < boiling:
            return "liquid"

        if temperature_c == boiling:
            return "liquid_gas"

        return "gas"

    def compare_materials(
        self,
        first_name: str,
        second_name: str
    ) -> Dict:

        first = self.get_material(first_name)
        second = self.get_material(second_name)

        return {
            "first": asdict(first),
            "second": asdict(second),
            "density_difference": (
                None
                if first.density is None or second.density is None
                else first.density - second.density
            ),
            "melting_point_difference": (
                None
                if first.melting_point is None
                or second.melting_point is None
                else first.melting_point - second.melting_point
            ),
            "boiling_point_difference": (
                None
                if first.boiling_point is None
                or second.boiling_point is None
                else first.boiling_point - second.boiling_point
            )
        }

    def get_material_report(self, name: str) -> Dict:
        material = self.get_material(name)

        return {
            "properties": asdict(material),
            "composition": self.get_composition(material.formula),
            "molar_mass_g_mol": self.calculate_molar_mass(
                material.formula
            ),
            "mass_percentages": self.calculate_mass_percentages(
                material.formula
            )
        }


def create_default_properties_engine():
    """기본 물질 데이터베이스 생성."""

    engine = ChemicalPropertiesEngine()

    materials = [
        ChemicalProperties(
            name="물",
            formula="H2O",
            density=997.0,
            melting_point=0.0,
            boiling_point=100.0,
            solid_specific_heat=2100.0,
            liquid_specific_heat=4184.0,
            gas_specific_heat=2010.0,
            state_at_25c="liquid",
            description="대표적인 극성 용매"
        ),
        ChemicalProperties(
            name="산소",
            formula="O2",
            density=1.429,
            melting_point=-218.79,
            boiling_point=-182.96,
            gas_specific_heat=918.0,
            state_at_25c="gas",
            description="생명 활동과 연소에 중요한 기체"
        ),
        ChemicalProperties(
            name="질소",
            formula="N2",
            density=1.251,
            melting_point=-210.0,
            boiling_point=-195.8,
            gas_specific_heat=1040.0,
            state_at_25c="gas",
            description="대기의 주요 구성 기체"
        ),
        ChemicalProperties(
            name="이산화탄소",
            formula="CO2",
            density=1.977,
            melting_point=-56.6,
            boiling_point=None,
            gas_specific_heat=844.0,
            state_at_25c="gas",
            description="온실효과와 탄소 순환에 관련된 기체"
        ),
        ChemicalProperties(
            name="철",
            formula="Fe",
            density=7874.0,
            melting_point=1538.0,
            boiling_point=2862.0,
            solid_specific_heat=449.0,
            state_at_25c="solid",
            description="대표적인 금속 원소"
        ),
        ChemicalProperties(
            name="구리",
            formula="Cu",
            density=8960.0,
            melting_point=1084.62,
            boiling_point=2562.0,
            solid_specific_heat=385.0,
            state_at_25c="solid",
            description="전기 전도성이 높은 금속"
        ),
        ChemicalProperties(
            name="염화나트륨",
            formula="NaCl",
            density=2165.0,
            melting_point=801.0,
            boiling_point=1465.0,
            solid_specific_heat=864.0,
            state_at_25c="solid",
            description="대표적인 이온성 화합물"
        ),
        ChemicalProperties(
            name="포도당",
            formula="C6H12O6",
            density=1540.0,
            melting_point=146.0,
            state_at_25c="solid",
            solid_specific_heat=1200.0,
            description="대표적인 단당류"
        ),
        ChemicalProperties(
            name="에탄올",
            formula="C2H6O",
            density=789.0,
            melting_point=-114.1,
            boiling_point=78.37,
            liquid_specific_heat=2440.0,
            state_at_25c="liquid",
            description="대표적인 유기 용매"
        )
    ]

    for material in materials:
        engine.register_material(material)

    return engine
