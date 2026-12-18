
"""
MY CHEMISTRY LAB
Nuclear Physics Engine

원자핵과 핵자의 구조 및 기본적인 핵물리량을
교육용으로 계산하는 엔진.

주의:
정밀한 핵구조 계산이나 핵반응 예측 엔진이 아니다.
"""

import math


class Nucleon:
    """핵자: 양성자 또는 중성자."""

    def __init__(self, nucleon_type, x=0.0, y=0.0):
        if nucleon_type not in ("proton", "neutron"):
            raise ValueError("핵자 유형이 올바르지 않습니다.")

        self.nucleon_type = nucleon_type
        self.x = float(x)
        self.y = float(y)

        self.mass_mev = (
            938.272 if nucleon_type == "proton"
            else 939.565
        )

        self.charge = (
            1 if nucleon_type == "proton" else 0
        )


class Nucleus:
    """원자핵."""

    def __init__(self, protons, neutrons, symbol="X"):
        if protons < 0 or neutrons < 0:
            raise ValueError("핵자 수는 음수일 수 없습니다.")

        self.protons = int(protons)
        self.neutrons = int(neutrons)
        self.symbol = symbol

        self.nucleons = []

        self._create_nucleons()

    def _create_nucleons(self):
        """핵자 객체 생성."""

        self.nucleons.clear()

        for _ in range(self.protons):
            self.nucleons.append(
                Nucleon("proton")
            )

        for _ in range(self.neutrons):
            self.nucleons.append(
                Nucleon("neutron")
            )

    @property
    def atomic_number(self):
        return self.protons

    @property
    def mass_number(self):
        return self.protons + self.neutrons

    @property
    def neutron_proton_ratio(self):
        if self.protons == 0:
            return None

        return self.neutrons / self.protons

    def get_data(self):
        return {
            "symbol": self.symbol,
            "protons": self.protons,
            "neutrons": self.neutrons,
            "atomic_number": self.atomic_number,
            "mass_number": self.mass_number,
            "neutron_proton_ratio": (
                self.neutron_proton_ratio
            ),
        }


class NuclearEngine:
    """원자핵 계산 엔진."""

    PROTON_MASS = 1.0072764666
    NEUTRON_MASS = 1.0086649160
    ATOMIC_MASS_UNIT_MEV = 931.494

    # 교육용 예시 데이터. 단위: 원자질량단위(u)
    ISOTOPES = {
        "H-1": {
            "symbol": "H",
            "protons": 1,
            "neutrons": 0,
            "atomic_mass": 1.007825,
        },
        "H-2": {
            "symbol": "H",
            "protons": 1,
            "neutrons": 1,
            "atomic_mass": 2.014102,
        },
        "H-3": {
            "symbol": "H",
            "protons": 1,
            "neutrons": 2,
            "atomic_mass": 3.016049,
        },
        "He-3": {
            "symbol": "He",
            "protons": 2,
            "neutrons": 1,
            "atomic_mass": 3.016029,
        },
        "He-4": {
            "symbol": "He",
            "protons": 2,
            "neutrons": 2,
            "atomic_mass": 4.002603,
        },
        "C-12": {
            "symbol": "C",
            "protons": 6,
            "neutrons": 6,
            "atomic_mass": 12.000000,
        },
        "C-13": {
            "symbol": "C",
            "protons": 6,
            "neutrons": 7,
            "atomic_mass": 13.003355,
        },
        "C-14": {
            "symbol": "C",
            "protons": 6,
            "neutrons": 8,
            "atomic_mass": 14.003242,
        },
        "O-16": {
            "symbol": "O",
            "protons": 8,
            "neutrons": 8,
            "atomic_mass": 15.994915,
        },
        "O-17": {
            "symbol": "O",
            "protons": 8,
            "neutrons": 9,
            "atomic_mass": 16.999132,
        },
        "O-18": {
            "symbol": "O",
            "protons": 8,
            "neutrons": 10,
            "atomic_mass": 17.999160,
        },
    }

    def __init__(self):
        self.nuclei = []
        self.time = 0.0
        self.paused = True

    def create_nucleus(
        self,
        protons,
        neutrons,
        symbol="X",
    ):
        nucleus = Nucleus(
            protons,
            neutrons,
            symbol,
        )

        self.nuclei.append(nucleus)

        return nucleus

    def create_isotope(self, isotope_name):
        """등록된 동위원소 생성."""

        if isotope_name not in self.ISOTOPES:
            raise ValueError("등록되지 않은 동위원소입니다.")

        data = self.ISOTOPES[isotope_name]

        nucleus = self.create_nucleus(
            protons=data["protons"],
            neutrons=data["neutrons"],
            symbol=data["symbol"],
        )

        return nucleus

    def calculate_mass_defect(self, nucleus):
        """
        원자 질량을 사용한 질량 결손 근사.

        전자 질량을 고려한 중성 원자의 질량을
        사용하므로 핵자 질량 합과 직접 비교하지 않는다.
        """

        isotope = None

        for name, data in self.ISOTOPES.items():
            if (
                data["symbol"] == nucleus.symbol
                and data["protons"] == nucleus.protons
                and data["neutrons"] == nucleus.neutrons
            ):
                isotope = data
                break

        if isotope is None:
            return None

        hydrogen_atom_mass = 1.007825032
        neutron_mass = 1.008664916

        separated_mass = (
            nucleus.protons * hydrogen_atom_mass
            + nucleus.neutrons * neutron_mass
        )

        return (
            separated_mass - isotope["atomic_mass"]
        )

    def calculate_binding_energy(self, nucleus):
        """등록된 동위원소의 결합 에너지 근사."""

        defect = self.calculate_mass_defect(nucleus)

        if defect is None:
            return None

        return (
            defect * self.ATOMIC_MASS_UNIT_MEV
        )

    def calculate_binding_energy_per_nucleon(
        self,
        nucleus,
    ):
        energy = self.calculate_binding_energy(nucleus)

        if energy is None or nucleus.mass_number == 0:
            return None

        return energy / nucleus.mass_number

    def estimate_nuclear_radius(self, nucleus):
        """
        핵 반지름 근사:
        R = r0 * A^(1/3)

        r0 = 1.2 fm
        """

        if nucleus.mass_number <= 0:
            return 0.0

        return (
            1.2
            * nucleus.mass_number ** (1 / 3)
        )

    def classify_isotope(self, nucleus):
        """등록된 자료를 기준으로 한 단순 분류."""

        for name, data in self.ISOTOPES.items():
            if (
                data["protons"] == nucleus.protons
                and data["neutrons"] == nucleus.neutrons
            ):
                return {
                    "classification": "registered_isotope",
                    "isotope": name,
                }

        return {
            "classification": "unknown_or_unregistered",
            "isotope": None,
        }

    def get_nucleus_data(self):
        """전체 원자핵 데이터."""

        results = []

        for nucleus in self.nuclei:
            results.append({
                **nucleus.get_data(),
                "mass_defect_u": (
                    self.calculate_mass_defect(nucleus)
                ),
                "binding_energy_mev": (
                    self.calculate_binding_energy(nucleus)
                ),
                "binding_energy_per_nucleon_mev": (
                    self.calculate_binding_energy_per_nucleon(
                        nucleus
                    )
                ),
                "estimated_radius_fm": (
                    self.estimate_nuclear_radius(nucleus)
                ),
                "isotope_info": (
                    self.classify_isotope(nucleus)
                ),
            })

        return results

    def remove_nucleus(self, index):
        if 0 <= index < len(self.nuclei):
            return self.nuclei.pop(index)

        return None

    def clear(self):
        self.nuclei.clear()
        self.time = 0.0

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

    def get_status(self):
        return {
            "time": self.time,
            "nucleus_count": len(self.nuclei),
            "total_protons": sum(
                n.protons for n in self.nuclei
            ),
            "total_neutrons": sum(
                n.neutrons for n in self.nuclei
            ),
            "paused": self.paused,
        }


def create_nuclear_engine():
    return NuclearEngine()
