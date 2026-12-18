
"""
MY CHEMISTRY LAB
Molecular Engine

분자 구조, 원자 배치, 분자 결합 및 분자 운동을
관리하는 교육용 시뮬레이션 엔진.

주의:
실제 양자화학 계산이 아닌 단순화된 분자 모델이다.
"""

import math
import random


class Atom:
    """분자를 구성하는 원자."""

    def __init__(
        self,
        element,
        x=0.0,
        y=0.0,
        mass=1.0,
        charge=0.0,
        radius=1.0,
    ):
        self.element = element
        self.x = float(x)
        self.y = float(y)

        self.mass = float(mass)
        self.charge = float(charge)
        self.radius = float(radius)

        self.vx = 0.0
        self.vy = 0.0


class Bond:
    """두 원자 사이의 결합."""

    def __init__(
        self,
        atom_a,
        atom_b,
        bond_order=1,
        bond_length=1.0,
        stiffness=100.0,
    ):
        self.atom_a = atom_a
        self.atom_b = atom_b

        self.bond_order = int(bond_order)
        self.bond_length = float(bond_length)
        self.stiffness = float(stiffness)

    def distance(self):
        dx = self.atom_b.x - self.atom_a.x
        dy = self.atom_b.y - self.atom_a.y

        return math.sqrt(dx * dx + dy * dy)


class Molecule:
    """분자 객체."""

    def __init__(
        self,
        name,
        formula,
        atoms=None,
        bonds=None,
        x=0.0,
        y=0.0,
    ):
        self.name = name
        self.formula = formula

        self.atoms = atoms or []
        self.bonds = bonds or []

        self.x = float(x)
        self.y = float(y)

        self.vx = 0.0
        self.vy = 0.0

        self.angle = 0.0
        self.angular_velocity = 0.0

        self.selected = False

    def add_atom(self, atom):
        self.atoms.append(atom)

    def add_bond(self, bond):
        self.bonds.append(bond)

    def atom_count(self):
        return len(self.atoms)

    def total_mass(self):
        return sum(atom.mass for atom in self.atoms)

    def center_of_mass(self):
        """질량중심 계산."""

        total = self.total_mass()

        if total <= 0:
            return self.x, self.y

        cx = sum(
            atom.x * atom.mass
            for atom in self.atoms
        ) / total

        cy = sum(
            atom.y * atom.mass
            for atom in self.atoms
        ) / total

        return cx, cy

    def kinetic_energy(self):
        """분자의 병진 운동 에너지."""

        mass = self.total_mass()

        return 0.5 * mass * (
            self.vx ** 2 + self.vy ** 2
        )

    def get_structure(self):
        """화면 표시용 원자 및 결합 정보."""

        return {
            "name": self.name,
            "formula": self.formula,
            "position": {
                "x": self.x,
                "y": self.y,
            },
            "atoms": [
                {
                    "element": atom.element,
                    "x": atom.x,
                    "y": atom.y,
                    "mass": atom.mass,
                    "charge": atom.charge,
                    "radius": atom.radius,
                }
                for atom in self.atoms
            ],
            "bonds": [
                {
                    "atom_a": self.atoms.index(
                        bond.atom_a
                    ),
                    "atom_b": self.atoms.index(
                        bond.atom_b
                    ),
                    "order": bond.bond_order,
                    "length": bond.distance(),
                }
                for bond in self.bonds
                if bond.atom_a in self.atoms
                and bond.atom_b in self.atoms
            ],
        }


class MolecularEngine:
    """분자 생성 및 운동 시뮬레이션."""

    ELEMENTS = {
        "H": {"mass": 1.008, "radius": 0.25},
        "C": {"mass": 12.011, "radius": 0.70},
        "N": {"mass": 14.007, "radius": 0.65},
        "O": {"mass": 15.999, "radius": 0.60},
        "S": {"mass": 32.06, "radius": 1.00},
        "Cl": {"mass": 35.45, "radius": 1.00},
    }

    def __init__(self):
        self.molecules = []

        self.time = 0.0
        self.temperature = 300.0

        self.paused = True
        self.time_step = 0.01

        self.interactions_enabled = True

    def create_atom(
        self,
        element,
        x=0.0,
        y=0.0,
        charge=0.0,
    ):
        if element not in self.ELEMENTS:
            raise ValueError(
                f"지원하지 않는 원소: {element}"
            )

        data = self.ELEMENTS[element]

        return Atom(
            element=element,
            x=x,
            y=y,
            mass=data["mass"],
            charge=charge,
            radius=data["radius"],
        )

    def create_molecule(
        self,
        name,
        formula,
        atom_data,
        bond_data,
        x=0.0,
        y=0.0,
    ):
        """
        atom_data:
            [{"element": "O", "x": 0, "y": 0}, ...]

        bond_data:
            [{"a": 0, "b": 1, "order": 1,
              "length": 1.0}, ...]
        """

        atoms = []

        for data in atom_data:
            atom = self.create_atom(
                element=data["element"],
                x=float(data.get("x", 0.0)) + x,
                y=float(data.get("y", 0.0)) + y,
                charge=data.get("charge", 0.0),
            )

            atoms.append(atom)

        bonds = []

        for data in bond_data:
            a = int(data["a"])
            b = int(data["b"])

            if not (
                0 <= a < len(atoms)
                and 0 <= b < len(atoms)
                and a != b
            ):
                raise ValueError(
                    "잘못된 결합 원자 번호"
                )

            bond = Bond(
                atom_a=atoms[a],
                atom_b=atoms[b],
                bond_order=data.get("order", 1),
                bond_length=data.get("length", 1.0),
                stiffness=data.get("stiffness", 100.0),
            )

            bonds.append(bond)

        molecule = Molecule(
            name=name,
            formula=formula,
            atoms=atoms,
            bonds=bonds,
            x=x,
            y=y,
        )

        self.molecules.append(molecule)

        return molecule

    def create_water(self, x=0.0, y=0.0):
        """물 분자 H2O."""

        return self.create_molecule(
            name="Water",
            formula="H2O",
            x=x,
            y=y,
            atom_data=[
                {"element": "O", "x": 0, "y": 0},
                {"element": "H", "x": -0.75, "y": 0.55},
                {"element": "H", "x": 0.75, "y": 0.55},
            ],
            bond_data=[
                {"a": 0, "b": 1, "order": 1, "length": 0.93},
                {"a": 0, "b": 2, "order": 1, "length": 0.93},
            ],
        )

    def create_oxygen(self, x=0.0, y=0.0):
        """산소 분자 O2."""

        return self.create_molecule(
            name="Oxygen",
            formula="O2",
            x=x,
            y=y,
            atom_data=[
                {"element": "O", "x": -0.6, "y": 0},
                {"element": "O", "x": 0.6, "y": 0},
            ],
            bond_data=[
                {"a": 0, "b": 1, "order": 2, "length": 1.21},
            ],
        )

    def create_hydrogen(self, x=0.0, y=0.0):
        """수소 분자 H2."""

        return self.create_molecule(
            name="Hydrogen",
            formula="H2",
            x=x,
            y=y,
            atom_data=[
                {"element": "H", "x": -0.37, "y": 0},
                {"element": "H", "x": 0.37, "y": 0},
            ],
            bond_data=[
                {"a": 0, "b": 1, "order": 1, "length": 0.74},
            ],
        )

    def create_carbon_dioxide(self, x=0.0, y=0.0):
        """이산화탄소 CO2."""

        return self.create_molecule(
            name="Carbon Dioxide",
            formula="CO2",
            x=x,
            y=y,
            atom_data=[
                {"element": "O", "x": -1.16, "y": 0},
                {"element": "C", "x": 0, "y": 0},
                {"element": "O", "x": 1.16, "y": 0},
            ],
            bond_data=[
                {"a": 0, "b": 1, "order": 2, "length": 1.16},
                {"a": 1, "b": 2, "order": 2, "length": 1.16},
            ],
        )

    def remove_molecule(self, index):
        if 0 <= index < len(self.molecules):
            return self.molecules.pop(index)

        return None

    def clear(self):
        self.molecules.clear()
        self.time = 0.0

    def set_temperature(self, temperature):
        if temperature < 0:
            raise ValueError(
                "온도는 절대영도보다 낮을 수 없습니다."
            )

        self.temperature = float(temperature)

    def initialize_thermal_motion(self):
        """
        교육용 무차원 모델의 초기 운동 속도.
        실제 SI 단위의 열속도와는 다르다.
        """

        if self.temperature == 0:
            for molecule in self.molecules:
                molecule.vx = 0.0
                molecule.vy = 0.0

            return

        for molecule in self.molecules:
            mass = max(molecule.total_mass(), 1e-9)

            scale = math.sqrt(
                self.temperature / mass
            )

            molecule.vx = random.gauss(0, scale)
            molecule.vy = random.gauss(0, scale)

            molecule.angular_velocity = random.gauss(
                0,
                scale * 0.1,
            )

    def calculate_bond_energy(self, molecule):
        """
        조화 진동자 근사에 따른 결합 에너지.

        실제 분자 전자구조 계산은 아니다.
        """

        energy = 0.0

        for bond in molecule.bonds:
            current = bond.distance()

            difference = (
                current - bond.bond_length
            )

            energy += (
                0.5
                * bond.stiffness
                * difference ** 2
            )

        return energy

    def update(self, dt=None):
        """분자 운동 업데이트."""

        if self.paused:
            return

        if dt is None:
            dt = self.time_step

        dt = max(
            0.0,
            min(float(dt), 0.05),
        )

        for molecule in self.molecules:
            molecule.x += molecule.vx * dt
            molecule.y += molecule.vy * dt

            molecule.angle += (
                molecule.angular_velocity * dt
            )

        self.time += dt

    def play(self):
        self.paused = False

    def pause(self):
        self.paused = True

    def reset(self):
        self.time = 0.0
        self.paused = True

        for molecule in self.molecules:
            molecule.vx = 0.0
            molecule.vy = 0.0
            molecule.angular_velocity = 0.0

    def total_kinetic_energy(self):
        return sum(
            molecule.kinetic_energy()
            for molecule in self.molecules
        )

    def total_bond_energy(self):
        return sum(
            self.calculate_bond_energy(molecule)
            for molecule in self.molecules
        )

    def get_molecule_data(self):
        return [
            {
                **molecule.get_structure(),
                "velocity": {
                    "x": molecule.vx,
                    "y": molecule.vy,
                },
                "angle": molecule.angle,
                "kinetic_energy": (
                    molecule.kinetic_energy()
                ),
                "bond_energy": (
                    self.calculate_bond_energy(molecule)
                ),
            }
            for molecule in self.molecules
        ]

    def get_status(self):
        return {
            "time": self.time,
            "temperature": self.temperature,
            "molecule_count": len(self.molecules),
            "atom_count": sum(
                m.atom_count()
                for m in self.molecules
            ),
            "kinetic_energy": (
                self.total_kinetic_energy()
            ),
            "bond_energy": (
                self.total_bond_energy()
            ),
            "paused": self.paused,
        }


def create_molecular_engine():
    return MolecularEngine()
