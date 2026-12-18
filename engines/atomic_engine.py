
"""
MY CHEMISTRY LAB
Atomic Structure Engine

원자핵, 전자 배치, 전자구름 및 에너지 준위 관리.

주의:
전자구름은 양자역학적 확률분포를 단순화한 교육용 표현이다.
정밀한 슈뢰딩거 방정식 수치해석 엔진은 아니다.
"""

import math
import random


class Nucleus:
    """원자핵."""

    def __init__(self, protons, neutrons):
        self.protons = max(0, int(protons))
        self.neutrons = max(0, int(neutrons))

    @property
    def atomic_number(self):
        return self.protons

    @property
    def mass_number(self):
        return self.protons + self.neutrons

    @property
    def charge(self):
        return self.protons

    def get_data(self):
        return {
            "protons": self.protons,
            "neutrons": self.neutrons,
            "atomic_number": self.atomic_number,
            "mass_number": self.mass_number,
            "charge": self.charge,
        }


class Electron:
    """전자."""

    def __init__(self, shell, orbital, spin):
        self.shell = int(shell)
        self.orbital = orbital
        self.spin = spin

        self.probability = 0.0
        self.x = 0.0
        self.y = 0.0


class AtomicOrbital:
    """원자 오비탈."""

    ORBITAL_TYPES = {
        "s": {
            "capacity": 2,
            "angular_momentum": 0,
        },
        "p": {
            "capacity": 6,
            "angular_momentum": 1,
        },
        "d": {
            "capacity": 10,
            "angular_momentum": 2,
        },
        "f": {
            "capacity": 14,
            "angular_momentum": 3,
        },
    }

    def __init__(self, shell, orbital_type):
        if orbital_type not in self.ORBITAL_TYPES:
            raise ValueError("잘못된 오비탈 유형")

        self.shell = int(shell)
        self.orbital_type = orbital_type

        self.capacity = self.ORBITAL_TYPES[
            orbital_type
        ]["capacity"]

        self.electrons = []

    def add_electron(self, spin=1):
        if len(self.electrons) >= self.capacity:
            return False

        self.electrons.append(
            Electron(
                shell=self.shell,
                orbital=self.orbital_type,
                spin=spin,
            )
        )

        return True


class Atom:
    """원자 전체 구조."""

    def __init__(
        self,
        name,
        symbol,
        protons,
        neutrons,
        electrons,
    ):
        self.name = name
        self.symbol = symbol

        self.nucleus = Nucleus(
            protons,
            neutrons,
        )

        self.electron_count = int(electrons)

        self.orbitals = []
        self.electron_cloud = []

        self.charge = (
            self.nucleus.protons
            - self.electron_count
        )

        self.x = 0.0
        self.y = 0.0

        self.selected = False

    def is_neutral(self):
        return self.charge == 0

    def mass_number(self):
        return self.nucleus.mass_number

    def get_electron_configuration(self):
        return [
            {
                "shell": orbital.shell,
                "orbital": orbital.orbital_type,
                "electrons": len(orbital.electrons),
            }
            for orbital in self.orbitals
        ]

    def get_data(self):
        return {
            "name": self.name,
            "symbol": self.symbol,
            "protons": self.nucleus.protons,
            "neutrons": self.nucleus.neutrons,
            "electrons": self.electron_count,
            "charge": self.charge,
            "mass_number": self.mass_number(),
            "neutral": self.is_neutral(),
            "electron_configuration": (
                self.get_electron_configuration()
            ),
        }


class AtomicEngine:
    """원자 생성과 전자구름 관리 엔진."""

    ELEMENTS = {
        1: ("Hydrogen", "H", 0),
        2: ("Helium", "He", 2),
        3: ("Lithium", "Li", 4),
        4: ("Beryllium", "Be", 5),
        5: ("Boron", "B", 6),
        6: ("Carbon", "C", 6),
        7: ("Nitrogen", "N", 7),
        8: ("Oxygen", "O", 8),
        9: ("Fluorine", "F", 10),
        10: ("Neon", "Ne", 10),
        11: ("Sodium", "Na", 12),
        12: ("Magnesium", "Mg", 12),
        13: ("Aluminium", "Al", 14),
        14: ("Silicon", "Si", 14),
        15: ("Phosphorus", "P", 16),
        16: ("Sulfur", "S", 16),
        17: ("Chlorine", "Cl", 18),
        18: ("Argon", "Ar", 22),
        19: ("Potassium", "K", 20),
        20: ("Calcium", "Ca", 20),
    }

    # 교육용 전자 배치 순서
    FILL_ORDER = [
        (1, "s", 2),
        (2, "s", 2),
        (2, "p", 6),
        (3, "s", 2),
        (3, "p", 6),
        (4, "s", 2),
        (3, "d", 10),
        (4, "p", 6),
        (5, "s", 2),
        (4, "d", 10),
        (5, "p", 6),
        (6, "s", 2),
        (4, "f", 14),
        (5, "d", 10),
        (6, "p", 6),
        (7, "s", 2),
    ]

    def __init__(self):
        self.atoms = []
        self.time = 0.0
        self.paused = True

        self.display_mode = "cloud"
        self.cloud_points = 500

    def create_atom(
        self,
        atomic_number,
        neutrons=None,
        electrons=None,
    ):
        atomic_number = int(atomic_number)

        if atomic_number not in self.ELEMENTS:
            raise ValueError(
                "현재 지원 범위는 원자번호 1~20입니다."
            )

        name, symbol, default_neutrons = (
            self.ELEMENTS[atomic_number]
        )

        if neutrons is None:
            neutrons = default_neutrons

        if electrons is None:
            electrons = atomic_number

        atom = Atom(
            name=name,
            symbol=symbol,
            protons=atomic_number,
            neutrons=neutrons,
            electrons=electrons,
        )

        self._build_electron_configuration(atom)

        self.generate_electron_cloud(atom)

        self.atoms.append(atom)

        return atom

    def _build_electron_configuration(self, atom):
        """오비탈에 전자 배치."""

        remaining = atom.electron_count

        for shell, orbital_type, capacity in (
            self.FILL_ORDER
        ):
            if remaining <= 0:
                break

            count = min(remaining, capacity)

            orbital = AtomicOrbital(
                shell,
                orbital_type,
            )

            for i in range(count):
                orbital.add_electron(
                    spin=1 if i % 2 == 0 else -1
                )

            atom.orbitals.append(orbital)

            remaining -= count

        if remaining > 0:
            raise ValueError(
                "지원하는 오비탈 범위를 초과했습니다."
            )

    def generate_electron_cloud(self, atom):
        """
        개념적인 전자구름 점 생성.

        점의 밀도는 실제 원자 오비탈의
        정밀한 확률밀도를 뜻하지 않는다.
        """

        points = []

        if atom.electron_count <= 0:
            atom.electron_cloud = points
            return points

        for _ in range(self.cloud_points):
            radius = random.random() ** 0.5

            angle = random.uniform(
                0,
                2 * math.pi,
            )

            points.append({
                "x": radius * math.cos(angle),
                "y": radius * math.sin(angle),
                "probability": random.random(),
            })

        atom.electron_cloud = points

        return points

    def set_cloud_resolution(self, count):
        self.cloud_points = max(
            50,
            min(int(count), 5000),
        )

        for atom in self.atoms:
            self.generate_electron_cloud(atom)

    def remove_atom(self, index):
        if 0 <= index < len(self.atoms):
            return self.atoms.pop(index)

        return None

    def clear(self):
        self.atoms.clear()
        self.time = 0.0

    def set_display_mode(self, mode):
        allowed = [
            "nucleus",
            "shell",
            "cloud",
            "orbital",
        ]

        if mode not in allowed:
            raise ValueError("지원하지 않는 표시 모드")

        self.display_mode = mode

    def update(self, dt=0.01):
        if self.paused:
            return

        dt = max(0.0, min(float(dt), 0.05))

        self.time += dt

    def play(self):
        self.paused = False

    def pause(self):
        self.paused = True

    def reset(self):
        self.time = 0.0
        self.paused = True

    def get_atom_data(self):
        return [
            {
                **atom.get_data(),
                "position": {
                    "x": atom.x,
                    "y": atom.y,
                },
                "electron_cloud": (
                    atom.electron_cloud
                ),
            }
            for atom in self.atoms
        ]

    def get_status(self):
        return {
            "time": self.time,
            "atom_count": len(self.atoms),
            "display_mode": self.display_mode,
            "cloud_resolution": self.cloud_points,
            "paused": self.paused,
        }


def create_atomic_engine():
    return AtomicEngine()
