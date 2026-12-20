
"""
MY CHEMISTRY LAB
Force Engine

물리적 힘 계산 엔진.

지원하는 힘:
- 중력
- 탄성력
- 마찰력
- 항력
- 전기력
- 만유인력
- 알짜힘
- 뉴턴의 운동 법칙

교육용 고전역학 모델이며,
실제 실험 환경의 모든 조건을 반영하지는 않는다.
"""

from dataclasses import dataclass
import math


@dataclass
class Force:
    name: str
    fx: float
    fy: float

    @property
    def magnitude(self):
        return math.hypot(self.fx, self.fy)


class ForceEngine:

    G = 6.67430e-11
    K = 8.9875517923e9

    def __init__(self):
        self.forces = []

    def clear(self):
        self.forces.clear()

    def add_force(self, name, fx, fy):
        fx = float(fx)
        fy = float(fy)

        if not math.isfinite(fx) or not math.isfinite(fy):
            raise ValueError("힘은 유한한 숫자여야 합니다.")

        force = Force(name, fx, fy)
        self.forces.append(force)
        return force

    def gravity(self, mass, g=9.80665):
        if mass <= 0 or g < 0:
            raise ValueError("질량은 양수, 중력가속도는 0 이상이어야 합니다.")

        return self.add_force(
            "gravity",
            0,
            mass * g
        )

    def spring_force(self, spring_constant, displacement_x,
                     displacement_y=0.0):
        if spring_constant < 0:
            raise ValueError("용수철 상수는 0 이상이어야 합니다.")

        return self.add_force(
            "spring",
            -spring_constant * displacement_x,
            -spring_constant * displacement_y
        )

    def friction(self, coefficient, normal_force,
                 velocity_x, velocity_y):
        if coefficient < 0 or normal_force < 0:
            raise ValueError("마찰계수와 수직항력은 0 이상이어야 합니다.")

        speed = math.hypot(velocity_x, velocity_y)

        if speed == 0:
            return self.add_force("friction", 0, 0)

        magnitude = coefficient * normal_force

        return self.add_force(
            "friction",
            -magnitude * velocity_x / speed,
            -magnitude * velocity_y / speed
        )

    def drag(self, drag_coefficient, density,
             area, velocity_x, velocity_y):
        if min(drag_coefficient, density, area) < 0:
            raise ValueError("항력 관련 값은 0 이상이어야 합니다.")

        speed = math.hypot(velocity_x, velocity_y)

        if speed == 0:
            return self.add_force("drag", 0, 0)

        magnitude = (
            0.5 * drag_coefficient
            * density * area * speed ** 2
        )

        return self.add_force(
            "drag",
            -magnitude * velocity_x / speed,
            -magnitude * velocity_y / speed
        )

    def coulomb_force(self, q1, q2, distance,
                      direction_x=1.0, direction_y=0.0):
        if distance <= 0:
            raise ValueError("거리는 0보다 커야 합니다.")

        direction_length = math.hypot(
            direction_x,
            direction_y
        )

        if direction_length == 0:
            raise ValueError("방향 벡터는 0일 수 없습니다.")

        magnitude = self.K * q1 * q2 / distance ** 2

        return self.add_force(
            "electric",
            magnitude * direction_x / direction_length,
            magnitude * direction_y / direction_length
        )

    def universal_gravity(self, m1, m2, distance,
                          direction_x=1.0, direction_y=0.0):
        if m1 <= 0 or m2 <= 0 or distance <= 0:
            raise ValueError("질량과 거리는 양수여야 합니다.")

        direction_length = math.hypot(
            direction_x,
            direction_y
        )

        if direction_length == 0:
            raise ValueError("방향 벡터는 0일 수 없습니다.")

        magnitude = (
            self.G * m1 * m2 / distance ** 2
        )

        return self.add_force(
            "universal_gravity",
            magnitude * direction_x / direction_length,
            magnitude * direction_y / direction_length
        )

    def net_force(self):
        fx = sum(force.fx for force in self.forces)
        fy = sum(force.fy for force in self.forces)

        return {
            "fx": fx,
            "fy": fy,
            "magnitude": math.hypot(fx, fy),
            "direction_degrees": math.degrees(
                math.atan2(fy, fx)
            )
        }

    def acceleration(self, mass):
        if mass <= 0:
            raise ValueError("질량은 0보다 커야 합니다.")

        net = self.net_force()

        return {
            "ax": net["fx"] / mass,
            "ay": net["fy"] / mass,
            "magnitude": net["magnitude"] / mass
        }

    def update_velocity(self, mass, vx, vy, dt):
        if mass <= 0 or dt <= 0:
            raise ValueError("질량과 시간 간격은 양수여야 합니다.")

        acceleration = self.acceleration(mass)

        return {
            "vx": vx + acceleration["ax"] * dt,
            "vy": vy + acceleration["ay"] * dt
        }

    def get_force_list(self):
        return [
            {
                "name": force.name,
                "fx": force.fx,
                "fy": force.fy,
                "magnitude": force.magnitude
            }
            for force in self.forces
        ]

    def get_summary(self, mass=None):
        result = {
            "forces": self.get_force_list(),
            "net_force": self.net_force()
        }

        if mass is not None:
            result["acceleration"] = self.acceleration(mass)

        return result


def create_force_engine():
    return ForceEngine()
