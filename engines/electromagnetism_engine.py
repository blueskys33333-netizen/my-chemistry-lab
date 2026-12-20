
"""
MY CHEMISTRY LAB
Electromagnetism Engine

교육용 전자기학 계산 엔진.

기능:
- 점전하 전기장
- 전기 퍼텐셜
- 여러 전하의 전기장 중첩
- 쿨롱 힘
- 로런츠 힘
- 균일 자기장
- 자기장 속 하전 입자의 운동
- 전기장과 자기장 에너지 밀도

단위:
- 거리: m
- 전하: C
- 전기장: N/C
- 전위: V
- 자기장: T
- 속도: m/s
- 힘: N

주의:
교육용 고전 전자기학 모델이다.
복잡한 전자기파, 양자전기역학,
시간에 따라 변하는 장의 완전한 해석은 지원하지 않는다.
"""

from dataclasses import dataclass
import math


@dataclass
class Charge:
    id: int
    x: float
    y: float
    z: float
    value: float


class ElectromagnetismEngine:

    K = 8.9875517923e9
    EPSILON_0 = 8.8541878128e-12
    MU_0 = 1.25663706212e-6

    def __init__(self):
        self.charges = {}
        self.next_id = 1

        self.electric_field = (0.0, 0.0, 0.0)
        self.magnetic_field = (0.0, 0.0, 0.0)

    @staticmethod
    def _finite(*values):
        return all(math.isfinite(float(v)) for v in values)

    def add_charge(self, x, y, value, z=0.0):
        """점전하 추가."""

        if not self._finite(x, y, z, value):
            raise ValueError("전하 정보는 유한한 숫자여야 합니다.")

        charge = Charge(
            id=self.next_id,
            x=float(x),
            y=float(y),
            z=float(z),
            value=float(value)
        )

        self.charges[charge.id] = charge
        self.next_id += 1

        return charge.id

    def remove_charge(self, charge_id):
        return self.charges.pop(charge_id, None) is not None

    def clear_charges(self):
        self.charges.clear()
        self.next_id = 1

    def set_electric_field(self, ex, ey, ez=0.0):
        """균일 전기장 설정."""

        if not self._finite(ex, ey, ez):
            raise ValueError("전기장 값이 올바르지 않습니다.")

        self.electric_field = (
            float(ex),
            float(ey),
            float(ez)
        )

    def set_magnetic_field(self, bx, by, bz=0.0):
        """균일 자기장 설정."""

        if not self._finite(bx, by, bz):
            raise ValueError("자기장 값이 올바르지 않습니다.")

        self.magnetic_field = (
            float(bx),
            float(by),
            float(bz)
        )

    def electric_field_from_charge(
        self, charge, x, y, z=0.0
    ):
        """한 점전하가 만드는 전기장."""

        dx = x - charge.x
        dy = y - charge.y
        dz = z - charge.z

        r_squared = dx ** 2 + dy ** 2 + dz ** 2

        if r_squared == 0:
            raise ValueError("전하 위치에서는 전기장을 계산할 수 없습니다.")

        r = math.sqrt(r_squared)
        factor = self.K * charge.value / r ** 3

        return (
            factor * dx,
            factor * dy,
            factor * dz
        )

    def calculate_electric_field(self, x, y, z=0.0):
        """모든 점전하가 만드는 전기장."""

        ex, ey, ez = self.electric_field

        for charge in self.charges.values():
            field = self.electric_field_from_charge(
                charge, x, y, z
            )

            ex += field[0]
            ey += field[1]
            ez += field[2]

        return {
            "ex": ex,
            "ey": ey,
            "ez": ez,
            "magnitude": math.sqrt(
                ex ** 2 + ey ** 2 + ez ** 2
            )
        }

    def calculate_potential(self, x, y, z=0.0):
        """전기 퍼텐셜 계산."""

        potential = 0.0

        for charge in self.charges.values():
            distance = math.sqrt(
                (x - charge.x) ** 2
                + (y - charge.y) ** 2
                + (z - charge.z) ** 2
            )

            if distance == 0:
                raise ValueError("전하 위치에서는 전위를 계산할 수 없습니다.")

            potential += (
                self.K * charge.value / distance
            )

        potential -= sum(
            0.0 for _ in ()
        )

        ex, ey, ez = self.electric_field

        potential -= (
            ex * x + ey * y + ez * z
        )

        return potential

    def coulomb_force(self, charge_value, x, y, z=0.0):
        """주어진 전하가 받는 전기력."""

        field = self.calculate_electric_field(x, y, z)

        fx = charge_value * field["ex"]
        fy = charge_value * field["ey"]
        fz = charge_value * field["ez"]

        return {
            "fx": fx,
            "fy": fy,
            "fz": fz,
            "magnitude": math.sqrt(
                fx ** 2 + fy ** 2 + fz ** 2
            )
        }

    @staticmethod
    def cross_product(a, b):
        """3차원 벡터 외적."""

        return (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0]
        )

    def lorentz_force(
        self,
        charge_value,
        velocity,
        electric_field=None,
        magnetic_field=None
    ):
        """
        로런츠 힘:
        F = q(E + v x B)
        """

        if electric_field is None:
            electric_field = self.electric_field

        if magnetic_field is None:
            magnetic_field = self.magnetic_field

        if not (
            len(velocity) == 3
            and len(electric_field) == 3
            and len(magnetic_field) == 3
        ):
            raise ValueError("벡터는 3개 성분이어야 합니다.")

        if not self._finite(
            charge_value,
            *velocity,
            *electric_field,
            *magnetic_field
        ):
            raise ValueError("입력값은 유한한 숫자여야 합니다.")

        magnetic_force = self.cross_product(
            velocity,
            magnetic_field
        )

        fx = charge_value * (
            electric_field[0] + magnetic_force[0]
        )

        fy = charge_value * (
            electric_field[1] + magnetic_force[1]
        )

        fz = charge_value * (
            electric_field[2] + magnetic_force[2]
        )

        return {
            "fx": fx,
            "fy": fy,
            "fz": fz,
            "magnitude": math.sqrt(
                fx ** 2 + fy ** 2 + fz ** 2
            )
        }

    def electric_energy_density(self, ex, ey, ez=0.0):
        """전기장 에너지 밀도."""

        field_squared = ex ** 2 + ey ** 2 + ez ** 2

        return (
            0.5
            * self.EPSILON_0
            * field_squared
        )

    def magnetic_energy_density(self, bx, by, bz=0.0):
        """자기장 에너지 밀도."""

        field_squared = bx ** 2 + by ** 2 + bz ** 2

        return (
            field_squared
            / (2 * self.MU_0)
        )

    def get_charge_list(self):
        return [
            {
                "id": charge.id,
                "x": charge.x,
                "y": charge.y,
                "z": charge.z,
                "value": charge.value
            }
            for charge in self.charges.values()
        ]

    def get_state(self):
        return {
            "charges": self.get_charge_list(),
            "next_id": self.next_id,
            "electric_field": list(self.electric_field),
            "magnetic_field": list(self.magnetic_field)
        }

    def load_state(self, state):
        """저장된 전자기학 상태 불러오기."""

        new_charges = {}

        for item in state.get("charges", []):
            charge = Charge(
                id=int(item["id"]),
                x=float(item["x"]),
                y=float(item["y"]),
                z=float(item.get("z", 0.0)),
                value=float(item["value"])
            )

            if charge.id <= 0:
                raise ValueError("잘못된 전하 ID입니다.")

            if not self._finite(
                charge.x, charge.y,
                charge.z, charge.value
            ):
                raise ValueError("잘못된 전하 데이터입니다.")

            if charge.id in new_charges:
                raise ValueError("중복된 전하 ID입니다.")

            new_charges[charge.id] = charge

        electric = tuple(
            map(float, state.get("electric_field", (0, 0, 0)))
        )

        magnetic = tuple(
            map(float, state.get("magnetic_field", (0, 0, 0)))
        )

        if len(electric) != 3 or len(magnetic) != 3:
            raise ValueError("장 벡터는 3개 성분이어야 합니다.")

        if not self._finite(*electric, *magnetic):
            raise ValueError("잘못된 장 데이터입니다.")

        largest_id = max(new_charges.keys(), default=0)

        self.charges = new_charges
        self.next_id = max(
            int(state.get("next_id", largest_id + 1)),
            largest_id + 1
        )

        self.electric_field = electric
        self.magnetic_field = magnetic


def create_electromagnetism_engine():
    return ElectromagnetismEngine()
