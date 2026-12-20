
import math
from typing import Dict, List, Tuple


class FieldEngine:
    """
    2D 공간의 전기장, 중력장 및 자기장 데이터를 계산한다.

    전기장과 중력장은 점원 근사로 계산한다.
    자기장은 외부에서 지정한 균일 자기장 모델을 제공한다.
    """

    COULOMB_CONSTANT = 8.9875517923e9
    GRAVITATIONAL_CONSTANT = 6.67430e-11
    MIN_DISTANCE = 1e-6

    def __init__(self):
        self.charges: Dict[str, Dict] = {}
        self.masses: Dict[str, Dict] = {}

        self.magnetic_field = 0.0
        self.uniform_electric_field = (0.0, 0.0)
        self.uniform_gravity_field = (0.0, -9.80665)

    def add_charge(
        self,
        charge_id: str,
        x: float,
        y: float,
        charge: float
    ):
        """점전하 등록. 전하 단위: C."""
        self.charges[charge_id] = {
            "id": charge_id,
            "x": float(x),
            "y": float(y),
            "charge": float(charge)
        }

    def remove_charge(self, charge_id: str):
        self.charges.pop(charge_id, None)

    def add_mass(
        self,
        mass_id: str,
        x: float,
        y: float,
        mass: float
    ):
        """질량원 등록. 질량 단위: kg."""
        if mass <= 0:
            raise ValueError("질량은 0보다 커야 합니다.")

        self.masses[mass_id] = {
            "id": mass_id,
            "x": float(x),
            "y": float(y),
            "mass": float(mass)
        }

    def remove_mass(self, mass_id: str):
        self.masses.pop(mass_id, None)

    def set_magnetic_field(self, tesla: float):
        """균일 자기장 설정. 단위: T."""
        self.magnetic_field = float(tesla)

    def set_uniform_electric_field(
        self,
        ex: float,
        ey: float
    ):
        """균일 전기장 설정. 단위: V/m."""
        self.uniform_electric_field = (
            float(ex),
            float(ey)
        )

    def set_uniform_gravity_field(
        self,
        gx: float,
        gy: float
    ):
        """균일 중력장 설정. 단위: m/s²."""
        self.uniform_gravity_field = (
            float(gx),
            float(gy)
        )

    def electric_field_at(
        self,
        x: float,
        y: float
    ) -> Tuple[float, float]:
        """지정 위치의 전체 전기장 계산."""
        ex, ey = self.uniform_electric_field

        for source in self.charges.values():
            dx = x - source["x"]
            dy = y - source["y"]

            r_squared = max(
                dx * dx + dy * dy,
                self.MIN_DISTANCE ** 2
            )

            r = math.sqrt(r_squared)

            factor = (
                self.COULOMB_CONSTANT
                * source["charge"]
                / (r_squared * r)
            )

            ex += factor * dx
            ey += factor * dy

        return ex, ey

    def electric_potential_at(
        self,
        x: float,
        y: float
    ) -> float:
        """지정 위치의 전기 퍼텐셜 계산. 단위: V."""
        potential = 0.0

        for source in self.charges.values():
            dx = x - source["x"]
            dy = y - source["y"]

            distance = max(
                math.hypot(dx, dy),
                self.MIN_DISTANCE
            )

            potential += (
                self.COULOMB_CONSTANT
                * source["charge"]
                / distance
            )

        uniform_ex, uniform_ey = (
            self.uniform_electric_field
        )

        potential -= (
            uniform_ex * x + uniform_ey * y
        )

        return potential

    def gravity_field_at(
        self,
        x: float,
        y: float
    ) -> Tuple[float, float]:
        """지정 위치의 중력장 계산."""
        gx, gy = self.uniform_gravity_field

        for source in self.masses.values():
            dx = source["x"] - x
            dy = source["y"] - y

            r_squared = max(
                dx * dx + dy * dy,
                self.MIN_DISTANCE ** 2
            )

            r = math.sqrt(r_squared)

            factor = (
                self.GRAVITATIONAL_CONSTANT
                * source["mass"]
                / (r_squared * r)
            )

            gx += factor * dx
            gy += factor * dy

        return gx, gy

    def magnetic_force(
        self,
        charge: float,
        vx: float,
        vy: float
    ) -> Tuple[float, float]:
        """
        z축 방향 균일 자기장에 의한 로런츠 힘.

        2D 운동, B=(0, 0, Bz) 가정.
        반환 단위: N.
        """
        fx = charge * vy * self.magnetic_field
        fy = -charge * vx * self.magnetic_field

        return fx, fy

    def electric_force(
        self,
        charge: float,
        x: float,
        y: float
    ) -> Tuple[float, float]:
        """전하가 받는 전기력 계산."""
        ex, ey = self.electric_field_at(x, y)

        return charge * ex, charge * ey

    def gravitational_force(
        self,
        mass: float,
        x: float,
        y: float
    ) -> Tuple[float, float]:
        """질량이 받는 중력 계산."""
        gx, gy = self.gravity_field_at(x, y)

        return mass * gx, mass * gy

    def get_field_data(
        self,
        x: float,
        y: float
    ) -> Dict:
        """한 위치의 전체 물리장 데이터 반환."""
        ex, ey = self.electric_field_at(x, y)
        gx, gy = self.gravity_field_at(x, y)

        return {
            "position": (x, y),
            "electric_field": (ex, ey),
            "electric_potential": (
                self.electric_potential_at(x, y)
            ),
            "gravity_field": (gx, gy),
            "magnetic_field_T": self.magnetic_field
        }

    def calculate_grid(
        self,
        x_values: List[float],
        y_values: List[float]
    ) -> List[Dict]:
        """격자상의 물리장 데이터를 계산한다."""
        results = []

        for x in x_values:
            for y in y_values:
                results.append(
                    self.get_field_data(x, y)
                )

        return results

    def reset(self):
        self.charges.clear()
        self.masses.clear()

        self.magnetic_field = 0.0
        self.uniform_electric_field = (0.0, 0.0)
        self.uniform_gravity_field = (0.0, -9.80665)

    def to_dict(self) -> Dict:
        return {
            "charges": list(self.charges.values()),
            "masses": list(self.masses.values()),
            "magnetic_field": self.magnetic_field,
            "uniform_electric_field": (
                self.uniform_electric_field
            ),
            "uniform_gravity_field": (
                self.uniform_gravity_field
            )
        }

    def load_dict(self, data: Dict):
        self.reset()

        for item in data.get("charges", []):
            self.add_charge(
                item["id"],
                item["x"],
                item["y"],
                item["charge"]
            )

        for item in data.get("masses", []):
            self.add_mass(
                item["id"],
                item["x"],
                item["y"],
                item["mass"]
            )

        self.set_magnetic_field(
            data.get("magnetic_field", 0.0)
        )

        self.set_uniform_electric_field(
            *data.get(
                "uniform_electric_field",
                (0.0, 0.0)
            )
        )

        self.set_uniform_gravity_field(
            *data.get(
                "uniform_gravity_field",
                (0.0, -9.80665)
            )
        )

        return self.to_dict()
