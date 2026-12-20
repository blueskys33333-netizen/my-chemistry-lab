
"""
MY CHEMISTRY LAB
Particle System Engine

2D 입자 시스템 관리 엔진.

기능:
- 입자 생성 및 제거
- 위치와 속도 관리
- 질량과 반지름 관리
- 입자 간 상호작용
- 중력 및 외부 힘
- 입자 충돌
- 경계 처리
- 입자 통계
- 상태 저장 및 불러오기

주의:
교육용 고전역학 근사 모델이다.
분자 수준의 실제 화학 반응이나 양자역학을
대신하지 않는다.
"""

from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Tuple
import math
import random


@dataclass
class Particle:
    id: int
    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0
    mass: float = 1.0
    radius: float = 2.0
    charge: float = 0.0
    temperature: float = 293.15
    kind: str = "generic"
    fixed: bool = False

    def validate(self):
        if self.mass <= 0:
            raise ValueError("질량은 0보다 커야 합니다.")

        if self.radius <= 0:
            raise ValueError("반지름은 0보다 커야 합니다.")

        if self.temperature < 0:
            raise ValueError("온도는 절대영도보다 낮을 수 없습니다.")

        values = (
            self.x, self.y, self.vx,
            self.vy, self.mass, self.radius,
            self.charge, self.temperature
        )

        if not all(math.isfinite(v) for v in values):
            raise ValueError("입자 값은 유한한 숫자여야 합니다.")


class ParticleSystem:
    """2차원 입자 시스템."""

    def __init__(
        self,
        width=100.0,
        height=100.0,
        gravity=(0.0, 0.0),
        boundary="bounce",
        random_seed=None
    ):
        if width <= 0 or height <= 0:
            raise ValueError("공간 크기는 0보다 커야 합니다.")

        if boundary not in ("bounce", "wrap", "open"):
            raise ValueError(
                "boundary는 bounce, wrap, open 중 하나여야 합니다."
            )

        self.width = float(width)
        self.height = float(height)
        self.gravity = tuple(map(float, gravity))
        self.boundary = boundary

        self.particles: Dict[int, Particle] = {}
        self.next_id = 1

        self.time = 0.0
        self.step_count = 0

        self.random = random.Random(random_seed)

    def add_particle(
        self,
        x,
        y,
        vx=0.0,
        vy=0.0,
        mass=1.0,
        radius=2.0,
        charge=0.0,
        temperature=293.15,
        kind="generic",
        fixed=False
    ):
        """새 입자 생성."""

        particle = Particle(
            id=self.next_id,
            x=float(x),
            y=float(y),
            vx=float(vx),
            vy=float(vy),
            mass=float(mass),
            radius=float(radius),
            charge=float(charge),
            temperature=float(temperature),
            kind=str(kind),
            fixed=bool(fixed)
        )

        particle.validate()

        if not self._inside(
            particle.x,
            particle.y,
            particle.radius
        ):
            raise ValueError("입자가 공간 밖에 있습니다.")

        self.particles[particle.id] = particle
        self.next_id += 1

        return particle.id

    def add_random_particles(
        self,
        count,
        mass=1.0,
        radius=1.5,
        temperature=293.15,
        kind="generic"
    ):
        """무작위 위치와 열운동 속도로 입자 생성."""

        if count < 0:
            raise ValueError("count는 0 이상이어야 합니다.")

        if radius <= 0:
            raise ValueError("반지름은 0보다 커야 합니다.")

        if radius * 2 > min(self.width, self.height):
            raise ValueError("입자 반지름이 공간보다 큽니다.")

        created = []

        # 온도가 높을수록 평균 속도가 커지는 단순 모델
        speed_scale = math.sqrt(
            max(temperature, 0.0) / 293.15
        )

        for _ in range(count):
            x = self.random.uniform(
                radius,
                self.width - radius
            )

            y = self.random.uniform(
                radius,
                self.height - radius
            )

            angle = self.random.uniform(
                0,
                2 * math.pi
            )

            speed = self.random.uniform(
                0.5,
                2.0
            ) * speed_scale

            particle_id = self.add_particle(
                x=x,
                y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                mass=mass,
                radius=radius,
                temperature=temperature,
                kind=kind
            )

            created.append(particle_id)

        return created

    def remove_particle(self, particle_id):
        """입자 제거."""

        if particle_id not in self.particles:
            return False

        del self.particles[particle_id]
        return True

    def clear(self):
        """모든 입자 제거."""

        self.particles.clear()
        self.time = 0.0
        self.step_count = 0
        self.next_id = 1

    def get_particle(self, particle_id):
        return self.particles.get(particle_id)

    def get_particles(self):
        return list(self.particles.values())

    def _inside(self, x, y, radius=0.0):
        return (
            radius <= x <= self.width - radius
            and radius <= y <= self.height - radius
        )

    def apply_force(self, particle_id, fx, fy):
        """특정 입자에 외부 힘 적용."""

        particle = self.get_particle(particle_id)

        if particle is None:
            return False

        if particle.fixed:
            return False

        particle.vx += float(fx) / particle.mass
        particle.vy += float(fy) / particle.mass

        return True

    def apply_gravity(self, gx=None, gy=None):
        """중력 가속도 설정."""

        if gx is None:
            gx = self.gravity[0]

        if gy is None:
            gy = self.gravity[1]

        self.gravity = (float(gx), float(gy))

    def apply_thermal_motion(self, particle_id, strength=0.1):
        """교육용 무작위 열운동 변화."""

        particle = self.get_particle(particle_id)

        if particle is None or particle.fixed:
            return False

        if strength < 0:
            raise ValueError("strength는 0 이상이어야 합니다.")

        scale = math.sqrt(
            max(particle.temperature, 0.0) / 293.15
        )

        particle.vx += self.random.gauss(
            0,
            strength * scale
        )

        particle.vy += self.random.gauss(
            0,
            strength * scale
        )

        return True

    def calculate_kinetic_energy(self, particle_id=None):
        """운동에너지 계산."""

        if particle_id is not None:
            particle = self.get_particle(particle_id)

            if particle is None:
                return None

            speed_squared = (
                particle.vx ** 2
                + particle.vy ** 2
            )

            return 0.5 * particle.mass * speed_squared

        return sum(
            0.5 * p.mass * (
                p.vx ** 2 + p.vy ** 2
            )
            for p in self.particles.values()
        )

    def calculate_momentum(self):
        """전체 운동량."""

        px = sum(
            p.mass * p.vx
            for p in self.particles.values()
        )

        py = sum(
            p.mass * p.vy
            for p in self.particles.values()
        )

        return {
            "px": px,
            "py": py,
            "magnitude": math.sqrt(px ** 2 + py ** 2)
        }

    def _resolve_boundary(self, particle):
        """공간 경계 처리."""

        r = particle.radius

        if self.boundary == "bounce":
            if particle.x - r < 0:
                particle.x = r
                particle.vx = abs(particle.vx)

            elif particle.x + r > self.width:
                particle.x = self.width - r
                particle.vx = -abs(particle.vx)

            if particle.y - r < 0:
                particle.y = r
                particle.vy = abs(particle.vy)

            elif particle.y + r > self.height:
                particle.y = self.height - r
                particle.vy = -abs(particle.vy)

        elif self.boundary == "wrap":
            particle.x %= self.width
            particle.y %= self.height

        elif self.boundary == "open":
            if not self._inside(
                particle.x,
                particle.y,
                particle.radius
            ):
                return False

        return True

    def _resolve_pair_collision(
        self,
        a,
        b,
        restitution=1.0
    ):
        """두 원형 입자의 단순 충돌 처리."""

        dx = b.x - a.x
        dy = b.y - a.y

        distance_squared = dx * dx + dy * dy
        minimum_distance = a.radius + b.radius

        if distance_squared >= minimum_distance ** 2:
            return False

        distance = math.sqrt(distance_squared)

        if distance == 0:
            nx, ny = 1.0, 0.0
            distance = 0.000001
        else:
            nx = dx / distance
            ny = dy / distance

        overlap = minimum_distance - distance

        inverse_a = 0.0 if a.fixed else 1.0 / a.mass
        inverse_b = 0.0 if b.fixed else 1.0 / b.mass
        inverse_total = inverse_a + inverse_b

        if inverse_total == 0:
            return False

        # 겹침 보정
        correction = overlap / inverse_total

        if not a.fixed:
            a.x -= nx * correction * inverse_a
            a.y -= ny * correction * inverse_a

        if not b.fixed:
            b.x += nx * correction * inverse_b
            b.y += ny * correction * inverse_b

        # 상대 속도
        relative_vx = b.vx - a.vx
        relative_vy = b.vy - a.vy

        velocity_normal = (
            relative_vx * nx
            + relative_vy * ny
        )

        if velocity_normal > 0:
            return True

        restitution = max(
            0.0,
            min(1.0, restitution)
        )

        impulse = (
            -(1 + restitution)
            * velocity_normal
            / inverse_total
        )

        impulse_x = impulse * nx
        impulse_y = impulse * ny

        if not a.fixed:
            a.vx -= impulse_x * inverse_a
            a.vy -= impulse_y * inverse_a

        if not b.fixed:
            b.vx += impulse_x * inverse_b
            b.vy += impulse_y * inverse_b

        return True

    def resolve_collisions(self, restitution=1.0):
        """모든 입자 쌍의 충돌 검사."""

        particles = list(self.particles.values())
        collisions = 0

        for i in range(len(particles)):
            for j in range(i + 1, len(particles)):
                if self._resolve_pair_collision(
                    particles[i],
                    particles[j],
                    restitution
                ):
                    collisions += 1

        return collisions

    def step(
        self,
        dt=0.01,
        collision=True,
        restitution=1.0,
        thermal_strength=0.0
    ):
        """입자 시스템 시간 업데이트."""

        if dt <= 0 or not math.isfinite(dt):
            raise ValueError("dt는 유한한 양수여야 합니다.")

        if thermal_strength < 0:
            raise ValueError("thermal_strength는 0 이상이어야 합니다.")

        particles = list(self.particles.values())

        # 속도 업데이트
        for particle in particles:

            if particle.fixed:
                continue

            particle.vx += self.gravity[0] * dt
            particle.vy += self.gravity[1] * dt

            if thermal_strength > 0:
                scale = math.sqrt(
                    max(particle.temperature, 0.0) / 293.15
                )

                particle.vx += self.random.gauss(
                    0,
                    thermal_strength * scale
                )

                particle.vy += self.random.gauss(
                    0,
                    thermal_strength * scale
                )

        # 위치 업데이트
        removed = []

        for particle in particles:

            if particle.fixed:
                continue

            particle.x += particle.vx * dt
            particle.y += particle.vy * dt

            if not self._resolve_boundary(particle):
                removed.append(particle.id)

        for particle_id in removed:
            self.remove_particle(particle_id)

        # 충돌 처리
        collision_count = 0

        if collision:
            collision_count = self.resolve_collisions(
                restitution
            )

        self.time += dt
        self.step_count += 1

        return {
            "time": self.time,
            "step": self.step_count,
            "particle_count": len(self.particles),
            "collisions": collision_count
        }

    def get_statistics(self):
        """시스템 통계."""

        particles = list(self.particles.values())

        if not particles:
            return {
                "particle_count": 0,
                "total_mass": 0.0,
                "kinetic_energy": 0.0,
                "average_speed": 0.0,
                "maximum_speed": 0.0,
                "momentum": {
                    "px": 0.0,
                    "py": 0.0,
                    "magnitude": 0.0
                }
            }

        speeds = [
            math.sqrt(
                p.vx ** 2 + p.vy ** 2
            )
            for p in particles
        ]

        return {
            "particle_count": len(particles),
            "total_mass": sum(
                p.mass for p in particles
            ),
            "kinetic_energy": self.calculate_kinetic_energy(),
            "average_speed": sum(speeds) / len(speeds),
            "maximum_speed": max(speeds),
            "momentum": self.calculate_momentum()
        }

    def get_state(self):
        """현재 상태를 저장 가능한 딕셔너리로 변환."""

        return {
            "width": self.width,
            "height": self.height,
            "gravity": list(self.gravity),
            "boundary": self.boundary,
            "time": self.time,
            "step_count": self.step_count,
            "next_id": self.next_id,
            "particles": [
                asdict(p)
                for p in self.particles.values()
            ]
        }

    def load_state(self, state):
        """저장된 상태 불러오기."""

        if (
            float(state["width"]) != self.width
            or float(state["height"]) != self.height
        ):
            raise ValueError("공간 크기가 일치하지 않습니다.")

        boundary = state.get("boundary", "bounce")

        if boundary not in ("bounce", "wrap", "open"):
            raise ValueError("잘못된 경계 조건입니다.")

        loaded = {}

        for data in state.get("particles", []):
            particle = Particle(**data)
            particle.validate()

            if particle.id in loaded:
                raise ValueError("중복된 입자 ID가 있습니다.")

            loaded[particle.id] = particle

        self.particles = loaded
        self.gravity = tuple(
            map(float, state.get("gravity", (0, 0)))
        )
        self.boundary = boundary
        self.time = float(state.get("time", 0.0))
        self.step_count = int(state.get("step_count", 0))

        largest_id = max(loaded.keys(), default=0)

        self.next_id = max(
            int(state.get("next_id", largest_id + 1)),
            largest_id + 1
        )


def create_particle_system(
    width=100,
    height=100,
    gravity=(0, 0),
    boundary="bounce",
    random_seed=None
):
    """입자 시스템 생성 함수."""

    return ParticleSystem(
        width=width,
        height=height,
        gravity=gravity,
        boundary=boundary,
        random_seed=random_seed
    )
