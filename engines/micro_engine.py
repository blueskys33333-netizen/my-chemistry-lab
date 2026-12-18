
"""
MY CHEMISTRY LAB
Micro Lab Physics Engine

2D 미시세계 입자 시뮬레이션 기초 엔진.

주의:
- 교육용 단순화 모델이다.
- 원자 및 분자의 실제 양자역학적 상태를
  완전히 계산하는 엔진은 아니다.
- 쿼크와 글루온의 실제 강한 상호작용은
  이 모델에서 계산하지 않는다.
"""

import math
import random


class Particle:
    """미시세계 입자 데이터."""

    def __init__(
        self,
        name,
        x=0.0,
        y=0.0,
        vx=0.0,
        vy=0.0,
        mass=1.0,
        charge=0.0,
        radius=1.0,
        particle_type="generic",
    ):
        self.name = name
        self.x = float(x)
        self.y = float(y)

        self.vx = float(vx)
        self.vy = float(vy)

        self.mass = max(float(mass), 1e-12)
        self.charge = float(charge)
        self.radius = max(float(radius), 0.0)

        self.particle_type = particle_type

        self.force_x = 0.0
        self.force_y = 0.0

    def kinetic_energy(self):
        """운동 에너지 계산."""

        speed_squared = self.vx ** 2 + self.vy ** 2

        return 0.5 * self.mass * speed_squared

    def speed(self):
        """속력."""

        return math.sqrt(
            self.vx ** 2 + self.vy ** 2
        )

    def position(self):
        """현재 위치."""

        return self.x, self.y

    def reset_force(self):
        self.force_x = 0.0
        self.force_y = 0.0


class MicroPhysicsEngine:
    """2D 미시세계 입자 운동 엔진."""

    BOLTZMANN_CONSTANT = 1.380649e-23

    # 교육용 무차원 모델의 기본값.
    # 실제 SI 단위 전기력 계산값이 아니다.
    COULOMB_SCALE = 1.0

    def __init__(self):
        self.particles = []

        self.time = 0.0
        self.temperature = 300.0

        self.electric_field_x = 0.0
        self.electric_field_y = 0.0

        self.paused = True

        self.time_step = 0.01

        self.boundary_enabled = False
        self.width = 100.0
        self.height = 100.0

        self.history = []

    def add_particle(self, particle):
        """입자 추가."""

        if not isinstance(particle, Particle):
            raise TypeError(
                "Particle 객체만 추가할 수 있습니다."
            )

        self.particles.append(particle)

        return particle

    def create_particle(
        self,
        name,
        x=0.0,
        y=0.0,
        vx=0.0,
        vy=0.0,
        mass=1.0,
        charge=0.0,
        radius=1.0,
        particle_type="generic",
    ):
        """입자를 생성하고 실험 공간에 추가."""

        particle = Particle(
            name=name,
            x=x,
            y=y,
            vx=vx,
            vy=vy,
            mass=mass,
            charge=charge,
            radius=radius,
            particle_type=particle_type,
        )

        return self.add_particle(particle)

    def remove_particle(self, index):
        """입자 제거."""

        if 0 <= index < len(self.particles):
            return self.particles.pop(index)

        return None

    def clear(self):
        """실험 공간 초기화."""

        self.particles.clear()
        self.time = 0.0
        self.history.clear()

    def set_temperature(self, temperature):
        """온도 설정."""

        if temperature < 0:
            raise ValueError(
                "온도는 절대영도보다 낮을 수 없습니다."
            )

        self.temperature = float(temperature)

    def set_electric_field(self, ex, ey):
        """외부 전기장 설정."""

        self.electric_field_x = float(ex)
        self.electric_field_y = float(ey)

    def set_boundary(
        self,
        enabled,
        width=100.0,
        height=100.0,
    ):
        """유한한 테스트 공간의 경계 설정."""

        self.boundary_enabled = bool(enabled)

        self.width = max(float(width), 1e-9)
        self.height = max(float(height), 1e-9)

    def calculate_electric_forces(self):
        """
        단순화된 쿨롱 상호작용 계산.

        실제 원자 내부 전자구름이나 양자 상태를
        계산하는 것은 아니다.
        """

        for particle in self.particles:
            particle.reset_force()

        count = len(self.particles)

        for i in range(count):
            first = self.particles[i]

            # 외부 전기장에 의한 힘
            first.force_x += (
                first.charge * self.electric_field_x
            )

            first.force_y += (
                first.charge * self.electric_field_y
            )

            for j in range(i + 1, count):
                second = self.particles[j]

                dx = second.x - first.x
                dy = second.y - first.y

                distance_squared = (
                    dx * dx + dy * dy
                )

                distance_squared = max(
                    distance_squared,
                    1e-6,
                )

                distance = math.sqrt(
                    distance_squared
                )

                force = (
                    self.COULOMB_SCALE
                    * first.charge
                    * second.charge
                    / distance_squared
                )

                fx = force * dx / distance
                fy = force * dy / distance

                first.force_x -= fx
                first.force_y -= fy

                second.force_x += fx
                second.force_y += fy

    def apply_thermal_motion(self):
        """
        온도에 따른 운동 속도 초기화.

        입자를 처음 배치하거나 온도를 변경할 때
        사용할 수 있는 단순 교육용 모델이다.
        매 프레임 호출하면 안 된다.
        """

        if self.temperature <= 0:
            for particle in self.particles:
                particle.vx = 0.0
                particle.vy = 0.0

            return

        for particle in self.particles:
            # 무차원 질량을 사용하는 단순 모델
            scale = math.sqrt(
                self.temperature / particle.mass
            )

            particle.vx = random.gauss(
                0.0,
                scale,
            )

            particle.vy = random.gauss(
                0.0,
                scale,
            )

    def update(self, dt=None):
        """입자 상태를 한 단계 업데이트."""

        if self.paused:
            return

        if dt is None:
            dt = self.time_step

        dt = max(
            0.0,
            min(float(dt), 0.05),
        )

        if dt == 0:
            return

        self.calculate_electric_forces()

        for particle in self.particles:
            ax = particle.force_x / particle.mass
            ay = particle.force_y / particle.mass

            # 반-암시적 오일러 적분
            particle.vx += ax * dt
            particle.vy += ay * dt

            particle.x += particle.vx * dt
            particle.y += particle.vy * dt

        if self.boundary_enabled:
            self.apply_boundaries()

        self.time += dt

    def apply_boundaries(self):
        """테스트용 사각 공간의 반사 경계."""

        for particle in self.particles:
            if particle.x < 0:
                particle.x = 0
                particle.vx = abs(particle.vx)

            elif particle.x > self.width:
                particle.x = self.width
                particle.vx = -abs(particle.vx)

            if particle.y < 0:
                particle.y = 0
                particle.vy = abs(particle.vy)

            elif particle.y > self.height:
                particle.y = self.height
                particle.vy = -abs(particle.vy)

    def play(self):
        self.paused = False

    def pause(self):
        self.paused = True

    def reset(self):
        """시간과 입자 운동 상태 초기화."""

        self.time = 0.0
        self.paused = True

        for particle in self.particles:
            particle.vx = 0.0
            particle.vy = 0.0
            particle.reset_force()

    def total_kinetic_energy(self):
        return sum(
            particle.kinetic_energy()
            for particle in self.particles
        )

    def average_speed(self):
        if not self.particles:
            return 0.0

        return sum(
            particle.speed()
            for particle in self.particles
        ) / len(self.particles)

    def get_particle_data(self):
        """화면 표시용 입자 데이터."""

        return [
            {
                "name": p.name,
                "x": p.x,
                "y": p.y,
                "vx": p.vx,
                "vy": p.vy,
                "speed": p.speed(),
                "mass": p.mass,
                "charge": p.charge,
                "radius": p.radius,
                "type": p.particle_type,
                "kinetic_energy": p.kinetic_energy(),
            }
            for p in self.particles
        ]

    def get_status(self):
        """현재 엔진 상태."""

        return {
            "time": self.time,
            "temperature": self.temperature,
            "particle_count": len(self.particles),
            "average_speed": self.average_speed(),
            "total_kinetic_energy": (
                self.total_kinetic_energy()
            ),
            "paused": self.paused,
        }


def create_micro_engine():
    """Micro Lab 엔진 생성."""

    return MicroPhysicsEngine()
