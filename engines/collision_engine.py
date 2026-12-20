
import math
from typing import Dict, List, Optional, Tuple


class CollisionEngine:
    """
    2D 원형 물체의 충돌을 계산하는 교육용 엔진.

    탄성 및 비탄성 충돌의 단순 고전역학 모델을 제공한다.
    실제 분자 충돌이나 양자역학적 산란을 계산하지 않는다.
    """

    EPSILON = 1e-10

    def __init__(self, restitution: float = 1.0):
        self.restitution = self._validate_restitution(restitution)
        self.history: List[Dict] = []

    def _validate_restitution(self, value: float) -> float:
        value = float(value)

        if not 0.0 <= value <= 1.0:
            raise ValueError(
                "반발계수는 0부터 1 사이여야 합니다."
            )

        return value

    def set_restitution(self, value: float):
        """반발계수를 변경한다."""
        self.restitution = self._validate_restitution(value)

    def detect_collision(
        self,
        a: Dict,
        b: Dict
    ) -> bool:
        """두 원형 물체가 겹치는지 검사한다."""
        dx = float(b["x"]) - float(a["x"])
        dy = float(b["y"]) - float(a["y"])

        distance_squared = dx * dx + dy * dy

        radius_sum = (
            float(a["radius"]) + float(b["radius"])
        )

        return distance_squared <= radius_sum ** 2

    def get_collision_normal(
        self,
        a: Dict,
        b: Dict
    ) -> Tuple[float, float]:
        """A에서 B 방향의 충돌 법선 벡터."""
        dx = float(b["x"]) - float(a["x"])
        dy = float(b["y"]) - float(a["y"])

        distance = math.hypot(dx, dy)

        if distance < self.EPSILON:
            return 1.0, 0.0

        return dx / distance, dy / distance

    def calculate_relative_velocity(
        self,
        a: Dict,
        b: Dict
    ) -> Tuple[float, float]:
        """A와 B의 상대 속도를 계산한다."""
        return (
            float(b["vx"]) - float(a["vx"]),
            float(b["vy"]) - float(a["vy"])
        )

    def calculate_momentum(
        self,
        particle: Dict
    ) -> Tuple[float, float]:
        """운동량 벡터를 계산한다."""
        mass = float(particle["mass"])

        return (
            mass * float(particle["vx"]),
            mass * float(particle["vy"])
        )

    def calculate_kinetic_energy(
        self,
        particle: Dict
    ) -> float:
        """운동에너지를 계산한다."""
        mass = float(particle["mass"])
        vx = float(particle["vx"])
        vy = float(particle["vy"])

        return 0.5 * mass * (vx * vx + vy * vy)

    def resolve_collision(
        self,
        a: Dict,
        b: Dict,
        restitution: Optional[float] = None
    ) -> Dict:
        """
        두 물체의 충돌 후 속도를 계산한다.

        입력 물체 형식:
        {
            "x": 0,
            "y": 0,
            "vx": 1,
            "vy": 0,
            "mass": 1,
            "radius": 1
        }

        입력 딕셔너리는 직접 수정하지 않는다.
        """

        a = dict(a)
        b = dict(b)

        for particle in (a, b):
            required = (
                "x", "y", "vx", "vy", "mass", "radius"
            )

            for key in required:
                if key not in particle:
                    raise ValueError(
                        f"물체 데이터에 {key}가 없습니다."
                    )

                particle[key] = float(particle[key])

            if particle["mass"] <= 0:
                raise ValueError("질량은 0보다 커야 합니다.")

            if particle["radius"] < 0:
                raise ValueError("반지름은 음수일 수 없습니다.")

        e = (
            self.restitution
            if restitution is None
            else self._validate_restitution(restitution)
        )

        if not self.detect_collision(a, b):
            return {
                "collision": False,
                "reason": "두 물체가 접촉하지 않았습니다.",
                "a": a,
                "b": b
            }

        nx, ny = self.get_collision_normal(a, b)

        relative_vx, relative_vy = (
            self.calculate_relative_velocity(a, b)
        )

        relative_normal_velocity = (
            relative_vx * nx + relative_vy * ny
        )

        # 이미 서로 멀어지고 있다면 충격량을 적용하지 않는다.
        if relative_normal_velocity >= 0:
            return {
                "collision": True,
                "resolved": False,
                "reason": "이미 서로 멀어지고 있습니다.",
                "a": a,
                "b": b
            }

        mass_a = a["mass"]
        mass_b = b["mass"]

        inverse_mass_a = 1.0 / mass_a
        inverse_mass_b = 1.0 / mass_b

        # 충격량의 크기
        impulse = (
            -(1.0 + e) * relative_normal_velocity
            / (inverse_mass_a + inverse_mass_b)
        )

        impulse_x = impulse * nx
        impulse_y = impulse * ny

        # 충돌 후 속도
        a["vx"] -= impulse_x * inverse_mass_a
        a["vy"] -= impulse_y * inverse_mass_a

        b["vx"] += impulse_x * inverse_mass_b
        b["vy"] += impulse_y * inverse_mass_b

        result = {
            "collision": True,
            "resolved": True,
            "restitution": e,
            "normal": (nx, ny),
            "impulse": impulse,
            "a": a,
            "b": b,
            "momentum_after": {
                "a": self.calculate_momentum(a),
                "b": self.calculate_momentum(b)
            },
            "kinetic_energy_after": (
                self.calculate_kinetic_energy(a)
                + self.calculate_kinetic_energy(b)
            )
        }

        self.history.append(result.copy())

        return result

    def correct_overlap(
        self,
        a: Dict,
        b: Dict,
        percentage: float = 0.8
    ) -> Dict:
        """
        겹친 물체의 위치를 보정한다.

        percentage는 0보다 크고 1 이하인 값이다.
        """
        percentage = float(percentage)

        if not 0.0 < percentage <= 1.0:
            raise ValueError(
                "보정 비율은 0보다 크고 1 이하여야 합니다."
            )

        a = dict(a)
        b = dict(b)

        nx, ny = self.get_collision_normal(a, b)

        dx = b["x"] - a["x"]
        dy = b["y"] - a["y"]

        distance = math.hypot(dx, dy)

        overlap = (
            a["radius"] + b["radius"] - distance
        )

        if overlap <= 0:
            return {"a": a, "b": b, "corrected": False}

        inverse_mass_a = 1.0 / float(a["mass"])
        inverse_mass_b = 1.0 / float(b["mass"])

        total_inverse_mass = (
            inverse_mass_a + inverse_mass_b
        )

        correction = (
            overlap * percentage / total_inverse_mass
        )

        a["x"] -= nx * correction * inverse_mass_a
        a["y"] -= ny * correction * inverse_mass_a

        b["x"] += nx * correction * inverse_mass_b
        b["y"] += ny * correction * inverse_mass_b

        return {
            "a": a,
            "b": b,
            "corrected": True,
            "overlap": overlap
        }

    def get_history(self) -> List[Dict]:
        return list(self.history)

    def clear_history(self):
        self.history.clear()

    def reset(self):
        self.history.clear()
        self.restitution = 1.0

    def to_dict(self) -> Dict:
        return {
            "restitution": self.restitution,
            "history": self.get_history()
        }

    def load_dict(self, data: Dict):
        self.restitution = self._validate_restitution(
            data.get("restitution", 1.0)
        )

        self.history = list(data.get("history", []))

        return self.to_dict()
