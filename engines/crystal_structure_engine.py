
"""
MY CHEMISTRY LAB
Crystal Structure Engine

교육용 결정 구조 계산 엔진

기능:
- 단순 입방 구조 (SC)
- 체심 입방 구조 (BCC)
- 면심 입방 구조 (FCC)
- 육방 밀집 구조 (HCP)의 기본 격자점
- 단위 격자 원자 수
- 배위수
- 충전율
- 격자 상수와 원자 반지름 관계
- 이론 밀도 계산
- 3차원 격자 좌표 생성
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple
import math


@dataclass
class CrystalStructure:
    name: str
    crystal_system: str
    lattice_parameter_nm: float
    atoms_per_cell: float
    coordination_number: int
    packing_factor: float
    lattice_points: List[Tuple[float, float, float]]

    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "crystal_system": self.crystal_system,
            "lattice_parameter_nm": self.lattice_parameter_nm,
            "atoms_per_cell": self.atoms_per_cell,
            "coordination_number": self.coordination_number,
            "packing_factor": self.packing_factor,
            "lattice_points": [
                list(point) for point in self.lattice_points
            ]
        }


class CrystalStructureEngine:
    """대표적인 결정 구조를 계산하고 격자 좌표를 생성한다."""

    AVOGADRO = 6.02214076e23

    STRUCTURES = {
        "SC": {
            "name": "단순 입방 구조",
            "crystal_system": "입방정계",
            "atoms_per_cell": 1.0,
            "coordination_number": 6,
            "packing_factor": math.pi / 6,
            "radius_factor": 0.5,
            "points": [
                (0, 0, 0)
            ]
        },
        "BCC": {
            "name": "체심 입방 구조",
            "crystal_system": "입방정계",
            "atoms_per_cell": 2.0,
            "coordination_number": 8,
            "packing_factor": math.sqrt(3) * math.pi / 8,
            "radius_factor": math.sqrt(3) / 4,
            "points": [
                (0, 0, 0),
                (0.5, 0.5, 0.5)
            ]
        },
        "FCC": {
            "name": "면심 입방 구조",
            "crystal_system": "입방정계",
            "atoms_per_cell": 4.0,
            "coordination_number": 12,
            "packing_factor": math.pi / (3 * math.sqrt(2)),
            "radius_factor": math.sqrt(2) / 4,
            "points": [
                (0, 0, 0),
                (0, 0.5, 0.5),
                (0.5, 0, 0.5),
                (0.5, 0.5, 0)
            ]
        }
    }

    HCP_BASIS = [
        (0, 0, 0),
        (2 / 3, 1 / 3, 0.5)
    ]

    def __init__(self):
        self.structures: Dict[str, CrystalStructure] = {}

    @staticmethod
    def _positive(value: float, name: str) -> float:
        value = float(value)

        if not math.isfinite(value) or value <= 0:
            raise ValueError(
                f"{name}은 0보다 큰 유한한 값이어야 합니다."
            )

        return value

    def get_structure_parameters(self, structure_type: str) -> Dict:
        """결정 구조의 기본 매개변수를 반환한다."""

        key = structure_type.upper()

        if key not in self.STRUCTURES:
            raise ValueError(
                "SC, BCC, FCC 중 하나를 선택해야 합니다."
            )

        data = self.STRUCTURES[key]

        return {
            "type": key,
            "name": data["name"],
            "crystal_system": data["crystal_system"],
            "atoms_per_cell": data["atoms_per_cell"],
            "coordination_number": data["coordination_number"],
            "packing_factor": data["packing_factor"],
            "radius_factor": data["radius_factor"]
        }

    def lattice_parameter_from_radius(
        self,
        structure_type: str,
        atomic_radius_nm: float
    ) -> float:
        """원자 반지름으로 입방 격자 상수를 계산한다."""

        radius = self._positive(
            atomic_radius_nm, "원자 반지름"
        )

        data = self.get_structure_parameters(structure_type)

        return radius / data["radius_factor"]

    def atomic_radius_from_lattice(
        self,
        structure_type: str,
        lattice_parameter_nm: float
    ) -> float:
        """격자 상수로 원자 반지름을 계산한다."""

        lattice = self._positive(
            lattice_parameter_nm, "격자 상수"
        )

        data = self.get_structure_parameters(structure_type)

        return lattice * data["radius_factor"]

    def calculate_theoretical_density(
        self,
        structure_type: str,
        molar_mass_g_mol: float,
        lattice_parameter_nm: float
    ) -> Dict:
        """
        이론 밀도 계산.

        밀도 = 단위 격자 내 질량 / 단위 격자 부피
        """

        molar_mass = self._positive(
            molar_mass_g_mol, "몰질량"
        )
        lattice = self._positive(
            lattice_parameter_nm, "격자 상수"
        )

        data = self.get_structure_parameters(structure_type)

        atoms = data["atoms_per_cell"]

        # nm^3 -> cm^3
        volume_cm3 = (lattice * 1e-7) ** 3

        cell_mass_g = (
            atoms * molar_mass / self.AVOGADRO
        )

        density = cell_mass_g / volume_cm3

        return {
            "density_g_cm3": density,
            "density_kg_m3": density * 1000,
            "cell_mass_g": cell_mass_g,
            "cell_volume_cm3": volume_cm3,
            "atoms_per_cell": atoms
        }

    def generate_unit_cell(
        self,
        structure_type: str,
        lattice_parameter_nm: float
    ) -> CrystalStructure:
        """입방 단위 격자 좌표를 생성한다."""

        lattice = self._positive(
            lattice_parameter_nm, "격자 상수"
        )

        key = structure_type.upper()
        data = self.get_structure_parameters(key)

        points = [
            (
                x * lattice,
                y * lattice,
                z * lattice
            )
            for x, y, z in data["points"]
        ]

        structure = CrystalStructure(
            name=data["name"],
            crystal_system=data["crystal_system"],
            lattice_parameter_nm=lattice,
            atoms_per_cell=data["atoms_per_cell"],
            coordination_number=data["coordination_number"],
            packing_factor=data["packing_factor"],
            lattice_points=points
        )

        self.structures[key] = structure
        return structure

    def generate_supercell(
        self,
        structure_type: str,
        lattice_parameter_nm: float,
        repetitions: Tuple[int, int, int] = (2, 2, 2)
    ) -> Dict:
        """여러 단위 격자를 연결한 3차원 좌표를 생성한다."""

        lattice = self._positive(
            lattice_parameter_nm, "격자 상수"
        )

        if len(repetitions) != 3:
            raise ValueError("반복 횟수는 3개여야 합니다.")

        nx, ny, nz = repetitions

        if any(
            not isinstance(n, int) or n < 1 or n > 20
            for n in repetitions
        ):
            raise ValueError(
                "각 방향 반복 횟수는 1~20의 정수여야 합니다."
            )

        data = self.get_structure_parameters(structure_type)

        coordinates = []

        for ix in range(nx):
            for iy in range(ny):
                for iz in range(nz):
                    for px, py, pz in data["points"]:
                        coordinates.append((
                            (ix + px) * lattice,
                            (iy + py) * lattice,
                            (iz + pz) * lattice
                        ))

        return {
            "structure_type": structure_type.upper(),
            "repetitions": repetitions,
            "unit_cell_count": nx * ny * nz,
            "atom_site_count": len(coordinates),
            "coordinates_nm": coordinates
        }

    def generate_hcp_basis(
        self,
        lattice_a_nm: float,
        lattice_c_nm: float
    ) -> Dict:
        """
        HCP 육방 밀집 구조의 기초 좌표를 생성한다.

        육방정계의 두 격자 상수 a, c를 사용한다.
        """

        a = self._positive(lattice_a_nm, "a 격자 상수")
        c = self._positive(lattice_c_nm, "c 격자 상수")

        coordinates = []

        for x, y, z in self.HCP_BASIS:
            coordinates.append((
                x * a,
                y * a,
                z * c
            ))

        return {
            "name": "육방 밀집 구조",
            "crystal_system": "육방정계",
            "lattice_a_nm": a,
            "lattice_c_nm": c,
            "basis_coordinates_nm": coordinates,
            "basis_atom_count": len(coordinates),
            "ideal_c_over_a": math.sqrt(8 / 3)
        }

    def calculate_hcp_unit_cell_volume(
        self,
        lattice_a_nm: float,
        lattice_c_nm: float
    ) -> float:
        """육방정계 단위 격자의 부피를 계산한다."""

        a = self._positive(lattice_a_nm, "a 격자 상수")
        c = self._positive(lattice_c_nm, "c 격자 상수")

        return (
            math.sqrt(3) / 2
            * a ** 2
            * c
        )

    def compare_structures(self) -> List[Dict]:
        """대표적인 입방 구조를 비교한다."""

        results = []

        for key in ("SC", "BCC", "FCC"):
            data = self.get_structure_parameters(key)

            results.append({
                "type": key,
                "name": data["name"],
                "atoms_per_cell": data["atoms_per_cell"],
                "coordination_number": data["coordination_number"],
                "packing_factor": data["packing_factor"]
            })

        return results

    def get_structure(self, structure_type: str) -> Optional[Dict]:
        """생성된 구조를 조회한다."""

        key = structure_type.upper()
        structure = self.structures.get(key)

        if structure is None:
            return None

        return structure.to_dict()

    def clear(self):
        """생성한 구조 기록을 초기화한다."""

        self.structures.clear()


def create_crystal_structure_engine():
    """결정 구조 엔진 생성."""

    return CrystalStructureEngine()
