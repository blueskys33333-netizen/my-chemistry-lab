
import math
from typing import Dict, List, Optional, Tuple


class InteractionEngine:
    """
    2D 교육용 입자 상호작용 엔진.

    실제 원자·분자 수준의 정밀한 상호작용을 계산하지 않는다.
    쿨롱 힘과 뉴턴 중력은 제한된 고전적 근사로 제공한다.
    """

    COULOMB_CONSTANT = 8.9875517923e9
    GRAVITATIONAL_CONSTANT = 6.67430e-11
    MIN_DISTANCE = 1e-9

    def __init__(self):
        self.particles: Dict[str, Dict] = {}
        self.interaction_history: List[Dict] = []

    def add_particle(
        self,
        particle_id: str,
        x: float,
        y: float,
        mass: float = 1.0,
        charge: float = 0.0,
        radius: float = 1.0,
        velocity_x: float = 0.0,
        velocity_y: float = 0.0
    ) -> Dict:
        """입자를 실험 공간에 등록한다."""

        if particle_id in self.particles:
            raise ValueError("이미 존재하는 입자 ID입니다.")

        if mass <= 0:
            raise ValueError("질량은 0보다 커야 합니다.")

        if radius < 0:
            raise ValueError("반지름은 음수일 수 없습니다.")

        particle = {
            "id": str(particle_id),
            "x": float(x),
            "y": float(y),
            "mass": float(mass),
            "charge": float(charge),
            "radius": float(radius),
            "vx": float(velocity_x),
            "vy": float(velocity_y)
        }

        self.particles[particle_id] = particle
        return particle.copy()

    def remove_particle(self, particle_id: str) -> bool:
        """입자를 제거한다."""
        return self.particles.pop(particle_id, None) is not None

    def get_particle(self, particle_id: str) -> Optional[Dict]:
        particle = self.particles.get(particle_id)

        if particle is None:
            return None

        return particle.copy()

    def get_particles(self) -> List[Dict]:
        return [
            particle.copy()
            for particle in self.particles.values()
        ]

    def distance(
        self,
        particle_a: Dict,
        particle_b: Dict
    ) -> float:
        """두 입자 사이 거리를 계산한다."""
        dx = particle_b["x"] - particle_a["x"]
        dy = particle_b["y"] - particle_a["y"]

        return math.sqrt(dx * dx + dy * dy)

    def direction(
        self,
        particle_a: Dict,
        particle_b: Dict
    ) -> Tuple[float, float]:
        """A에서 B 방향의 단위 벡터."""
        dx = particle_b["x"] - particle_a["x"]
        dy = particle_b["y"] - particle_a["y"]

        distance = math.hypot(dx, dy)

        if distance <= self.MIN_DISTANCE:
            return 0.0, 0.0

        return dx / distance, dy / distance

    def coulomb_force(
        self,
        particle_a: Dict,
        particle_b: Dict
    ) -> Dict:
        """
        두 점전하 사이의 쿨롱 힘.

        반환 벡터는 A가 받는 힘이다.
        SI 단위계를 사용하는 경우 위치는 m,
        전하는 C로 입력해야 한다.
        """
        dx = particle_b["x"] - particle_a["x"]
        dy = particle_b["y"] - particle_a["y"]

        r_squared = dx * dx + dy * dy
        r_squared = max(
            r_squared,
            self.MIN_DISTANCE ** 2
        )

        r = math.sqrt(r_squared)

        force_magnitude = (
            self.COULOMB_CONSTANT
            * particle_a["charge"]
            * particle_b["charge"]
            / r_squared
        )

        fx = -force_magnitude * dx / r
        fy = -force_magnitude * dy / r

        return {
            "fx": fx,
            "fy": fy,
            "magnitude": abs(force_magnitude),
            "distance": r
        }

    def gravitational_force(
        self,
        particle_a: Dict,
        particle_b: Dict
    ) -> Dict:
        """
        두 질점 사이의 뉴턴 중력.

        반환 벡터는 A가 받는 힘이다.
        """
        dx = particle_b["x"] - particle_a["x"]
        dy = particle_b["y"] - particle_a["y"]

        r_squared = dx * dx + dy * dy
        r_squared = max(
            r_squared,
            self.MIN_DISTANCE ** 2
        )

        r = math.sqrt(r_squared)

        magnitude = (
            self.GRAVITATIONAL_CONSTANT
            * particle_a["mass"]
            * particle_b["mass"]
            / r_squared
        )

        return {
            "fx": magnitude * dx / r,
            "fy": magnitude * dy / r,
            "magnitude": magnitude,
            "distance": r
        }

    def detect_collision(
        self,
        particle_a: Dict,
        particle_b: Dict
    ) -> bool:
        """두 원형 입자가 겹치는지 확인한다."""
        distance = self.distance(
            particle_a,
            particle_b
        )

        combined_radius = (
            particle_a["radius"]
            + particle_b["radius"]
        )

        return distance <= combined_radius

    def calculate_pair_interaction(
        self,
        particle_id_a: str,
        particle_id_b: str
    ) -> Dict:
        """두 입자 사이의 상호작용을 종합 계산한다."""
        a = self.particles[particle_id_a]
        b = self.particles[particle_id_b]

        electric = self.coulomb_force(a, b)
        gravity = self.gravitational_force(a, b)

        result = {
            "particle_a": particle_id_a,
            "particle_b": particle_id_b,
            "distance": self.distance(a, b),
            "electric_force": electric,
            "gravitational_force": gravity,
            "collision": self.detect_collision(a, b)
        }

        self.interaction_history.append(result.copy())

        return result

    def calculate_all_interactions(self) -> List[Dict]:
        """모든 입자 쌍의 상호작용을 계산한다."""
        particle_ids = list(self.particles.keys())
        results = []

        for i in range(len(particle_ids)):
            for j in range(i + 1, len(particle_ids)):
                results.append(
                    self.calculate_pair_interaction(
                        particle_ids[i],
                        particle_ids[j]
                    )
                )

        return results

    def clear_history(self):
        self.interaction_history.clear()

    def reset(self):
        self.particles.clear()
        self.interaction_history.clear()

    def to_dict(self) -> Dict:
        return {
            "particles": self.get_particles(),
            "interaction_history": self.interaction_history.copy()
        }

    def load_dict(self, data: Dict):
        self.reset()

        for particle in data.get("particles", []):
            self.add_particle(
                particle_id=particle["id"],
                x=particle["x"],
                y=particle["y"],
                mass=particle["mass"],
                charge=particle["charge"],
                radius=particle["radius"],
                velocity_x=particle.get("vx", 0.0),
                velocity_y=particle.get("vy", 0.0)
            )

        self.interaction_history = data.get(
            "interaction_history",
            []
        )

        return self.to_dict()
