
"""
MY CHEMISTRY LAB
Quantum Mechanics Engine

교육용 양자역학 계산 엔진.

포함 기능:
- 1차원 무한 퍼텐셜 우물
- 파동함수 계산
- 확률밀도 계산
- 에너지 준위
- 위치 및 운동량 불확정성
- 확률분포 샘플링

주의:
일반적인 1차원 모델이며 실제 다전자 원자의
정밀한 양자화학 계산을 수행하지 않는다.
"""

import math
import random


class QuantumParticle:
    """양자 입자."""

    def __init__(
        self,
        name="Electron",
        mass=9.1093837e-31,
        charge=-1.602176634e-19,
    ):
        self.name = name
        self.mass = float(mass)
        self.charge = float(charge)

        self.position = 0.0
        self.momentum = 0.0

        self.quantum_number = 1


class QuantumEngine:
    """양자역학 계산 엔진."""

    HBAR = 1.054571817e-34
    PLANCK = 6.62607015e-34
    ELECTRON_MASS = 9.1093837e-31
    EV = 1.602176634e-19

    def __init__(self):
        self.particles = []

        self.time = 0.0
        self.paused = True

        self.box_length = 1e-9
        self.grid_points = 300

        self.potential_energy = 0.0

        self.model = "infinite_well"

    def add_particle(self, particle):
        if not isinstance(particle, QuantumParticle):
            raise TypeError(
                "QuantumParticle 객체가 필요합니다."
            )

        self.particles.append(particle)

        return particle

    def create_electron(self, quantum_number=1):
        electron = QuantumParticle()

        electron.quantum_number = max(
            1,
            int(quantum_number),
        )

        self.particles.append(electron)

        return electron

    def set_box_length(self, length):
        length = float(length)

        if length <= 0:
            raise ValueError(
                "상자의 길이는 0보다 커야 합니다."
            )

        self.box_length = length

    def set_grid_points(self, count):
        self.grid_points = max(
            50,
            min(int(count), 2000),
        )

    def energy_level(
        self,
        quantum_number,
        mass=None,
    ):
        """
        1차원 무한 퍼텐셜 우물 에너지 준위.

        E_n = n²h² / (8mL²)
        """

        n = int(quantum_number)

        if n < 1:
            raise ValueError(
                "양자수는 1 이상이어야 합니다."
            )

        if mass is None:
            mass = self.ELECTRON_MASS

        mass = float(mass)

        if mass <= 0:
            raise ValueError(
                "질량은 0보다 커야 합니다."
            )

        energy = (
            n ** 2
            * self.PLANCK ** 2
            / (
                8
                * mass
                * self.box_length ** 2
            )
        )

        return {
            "quantum_number": n,
            "energy_joule": energy,
            "energy_ev": energy / self.EV,
        }

    def wavefunction(
        self,
        position,
        quantum_number=1,
        length=None,
    ):
        """
        무한 퍼텐셜 우물의 정규화된 파동함수.

        0 < x < L:
        psi = sqrt(2/L) sin(n*pi*x/L)
        """

        if length is None:
            length = self.box_length

        x = float(position)
        n = int(quantum_number)

        if length <= 0 or n < 1:
            raise ValueError("잘못된 입력값입니다.")

        if x < 0 or x > length:
            return 0.0

        return (
            math.sqrt(2.0 / length)
            * math.sin(n * math.pi * x / length)
        )

    def probability_density(
        self,
        position,
        quantum_number=1,
        length=None,
    ):
        """확률밀도 |psi|²."""

        psi = self.wavefunction(
            position,
            quantum_number,
            length,
        )

        return psi ** 2

    def probability_in_region(
        self,
        start,
        end,
        quantum_number=1,
        samples=1000,
    ):
        """구간 내 확률을 수치적분으로 근사."""

        length = self.box_length

        start = max(0.0, float(start))
        end = min(length, float(end))

        if end <= start:
            return 0.0

        samples = max(10, int(samples))

        dx = (end - start) / samples

        total = 0.0

        for i in range(samples):
            x = start + (i + 0.5) * dx

            total += self.probability_density(
                x,
                quantum_number,
            )

        return max(
            0.0,
            min(1.0, total * dx),
        )

    def position_uncertainty(self):
        """
        무한 퍼텐셜 우물의 n번째 고유상태에서
        위치 표준편차를 계산한다.
        """

        n = 1

        if self.particles:
            n = self.particles[0].quantum_number

        L = self.box_length

        mean_x = L / 2.0

        mean_x_squared = (
            L ** 2
            * (
                1.0 / 3.0
                - 1.0 / (2.0 * math.pi ** 2 * n ** 2)
            )
        )

        variance = mean_x_squared - mean_x ** 2

        return math.sqrt(max(0.0, variance))

    def momentum_uncertainty(self):
        """
        무한 퍼텐셜 우물의 운동량 표준편차.
        """

        n = 1

        if self.particles:
            n = self.particles[0].quantum_number

        return (
            n
            * math.pi
            * self.HBAR
            / self.box_length
        )

    def uncertainty_product(self):
        return (
            self.position_uncertainty()
            * self.momentum_uncertainty()
        )

    def get_uncertainty_data(self):
        dx = self.position_uncertainty()
        dp = self.momentum_uncertainty()

        return {
            "position_uncertainty": dx,
            "momentum_uncertainty": dp,
            "uncertainty_product": dx * dp,
            "heisenberg_limit": self.HBAR / 2,
        }

    def generate_wavefunction_data(
        self,
        quantum_number=1,
    ):
        """그래프용 파동함수 데이터."""

        result = []

        for i in range(self.grid_points + 1):
            x = (
                self.box_length
                * i
                / self.grid_points
            )

            psi = self.wavefunction(
                x,
                quantum_number,
            )

            result.append({
                "x": x,
                "wavefunction": psi,
                "probability_density": psi ** 2,
            })

        return result

    def sample_position(
        self,
        quantum_number=1,
        count=1,
    ):
        """
        확률밀도에 따른 위치 표본 추출.

        최대 확률밀도를 이용한 거부 표본추출.
        """

        count = max(1, min(int(count), 10000))

        n = int(quantum_number)

        if n < 1:
            raise ValueError("양자수는 1 이상이어야 합니다.")

        samples = []

        while len(samples) < count:
            x = random.uniform(
                0,
                self.box_length,
            )

            probability = self.probability_density(
                x,
                n,
            )

            if random.random() <= probability * (
                self.box_length / 2.0
            ):
                samples.append(x)

        return samples

    def get_energy_levels(self, maximum_n=10):
        maximum_n = max(
            1,
            min(int(maximum_n), 100),
        )

        return [
            self.energy_level(n)
            for n in range(1, maximum_n + 1)
        ]

    def update(self, dt=0.01):
        if self.paused:
            return

        dt = max(
            0.0,
            min(float(dt), 0.05),
        )

        self.time += dt

    def play(self):
        self.paused = False

    def pause(self):
        self.paused = True

    def reset(self):
        self.time = 0.0
        self.paused = True

    def clear(self):
        self.particles.clear()
        self.time = 0.0

    def get_status(self):
        return {
            "time": self.time,
            "particle_count": len(self.particles),
            "box_length": self.box_length,
            "grid_points": self.grid_points,
            "model": self.model,
            "paused": self.paused,
        }


def create_quantum_engine():
    return QuantumEngine()
