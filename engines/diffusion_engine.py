
import math
from typing import Dict, List, Optional, Tuple


class DiffusionEngine:
    """
    2D 격자 기반 확산 엔진.

    Fick의 제2법칙을 유한차분법으로 근사한다.
    격자 경계는 기본적으로 무유속(Neumann) 경계로 처리한다.

    주의:
    - 균일한 매질과 일정한 확산 계수를 가정한다.
    - 실제 분자 단위의 확산이나 유체 흐름은 계산하지 않는다.
    """

    def __init__(
        self,
        width: int = 50,
        height: int = 50,
        diffusion_coefficient: float = 0.1,
        cell_size: float = 1.0
    ):
        self.width = self._validate_dimension(width)
        self.height = self._validate_dimension(height)

        self.diffusion_coefficient = float(
            diffusion_coefficient
        )
        self.cell_size = float(cell_size)

        if self.diffusion_coefficient < 0:
            raise ValueError("확산 계수는 음수일 수 없습니다.")

        if self.cell_size <= 0:
            raise ValueError("격자 크기는 0보다 커야 합니다.")

        self.concentration = [
            [0.0 for _ in range(self.width)]
            for _ in range(self.height)
        ]

        self.simulation_time = 0.0
        self.history: List[Dict] = []

    def _validate_dimension(self, value: int) -> int:
        value = int(value)

        if value < 2:
            raise ValueError("격자 크기는 최소 2여야 합니다.")

        if value > 500:
            raise ValueError("격자 크기는 최대 500입니다.")

        return value

    def set_diffusion_coefficient(self, value: float):
        value = float(value)

        if value < 0:
            raise ValueError("확산 계수는 음수일 수 없습니다.")

        self.diffusion_coefficient = value

    def set_concentration(
        self,
        x: int,
        y: int,
        value: float
    ):
        """특정 격자 위치의 농도를 설정한다."""
        if not (0 <= x < self.width):
            raise IndexError("x 좌표가 격자 범위를 벗어났습니다.")

        if not (0 <= y < self.height):
            raise IndexError("y 좌표가 격자 범위를 벗어났습니다.")

        value = float(value)

        if not math.isfinite(value) or value < 0:
            raise ValueError("농도는 유한한 0 이상의 값이어야 합니다.")

        self.concentration[y][x] = value

    def add_concentration(
        self,
        x: int,
        y: int,
        amount: float
    ):
        """특정 위치에 농도를 추가한다."""
        amount = float(amount)

        if amount < 0 or not math.isfinite(amount):
            raise ValueError("추가량은 유한한 0 이상의 값이어야 합니다.")

        self.set_concentration(
            x,
            y,
            self.concentration[y][x] + amount
        )

    def add_source(
        self,
        x: int,
        y: int,
        amount: float,
        radius: int = 0
    ):
        """원형 영역에 농도를 추가한다."""
        radius = int(radius)

        if radius < 0:
            raise ValueError("반지름은 음수일 수 없습니다.")

        amount = float(amount)

        if amount < 0 or not math.isfinite(amount):
            raise ValueError("추가량은 유한한 0 이상의 값이어야 합니다.")

        cells = []

        for cy in range(max(0, y - radius), min(self.height, y + radius + 1)):
            for cx in range(max(0, x - radius), min(self.width, x + radius + 1)):
                distance = math.hypot(cx - x, cy - y)

                if distance <= radius:
                    cells.append((cx, cy))

        if radius == 0:
            cells = [(x, y)]

        if not cells:
            raise ValueError("농도를 추가할 위치가 격자 밖입니다.")

        portion = amount / len(cells)

        for cx, cy in cells:
            self.add_concentration(cx, cy, portion)

    def get_total_amount(self) -> float:
        """격자 전체의 농도 합을 계산한다."""
        return sum(
            sum(row)
            for row in self.concentration
        )

    def get_average_concentration(self) -> float:
        return (
            self.get_total_amount()
            / (self.width * self.height)
        )

    def get_max_concentration(self) -> float:
        return max(
            max(row)
            for row in self.concentration
        )

    def get_min_concentration(self) -> float:
        return min(
            min(row)
            for row in self.concentration
        )

    def calculate_stable_timestep(self) -> float:
        """
        2D 명시적 확산 계산의 안정성 조건.

        dt <= dx² / (4D)
        """
        if self.diffusion_coefficient == 0:
            return float("inf")

        return (
            self.cell_size ** 2
            / (4.0 * self.diffusion_coefficient)
        )

    def step(self, dt: float):
        """확산 방정식을 한 시간 단계 계산한다."""
        dt = float(dt)

        if dt <= 0 or not math.isfinite(dt):
            raise ValueError("시간 간격은 유한한 양수여야 합니다.")

        if self.diffusion_coefficient == 0:
            self.simulation_time += dt
            return self.concentration

        max_dt = self.calculate_stable_timestep()

        if dt > max_dt:
            raise ValueError(
                f"시간 간격이 안정성 조건을 초과했습니다. "
                f"최대 허용 dt: {max_dt:.6g}"
            )

        alpha = (
            self.diffusion_coefficient
            * dt
            / (self.cell_size ** 2)
        )

        old = self.concentration

        new = [
            [0.0 for _ in range(self.width)]
            for _ in range(self.height)
        ]

        for y in range(self.height):
            for x in range(self.width):
                center = old[y][x]

                left = old[y][x - 1] if x > 0 else center
                right = old[y][x + 1] if x < self.width - 1 else center

                up = old[y - 1][x] if y > 0 else center
                down = old[y + 1][x] if y < self.height - 1 else center

                laplacian = (
                    left + right + up + down
                    - 4.0 * center
                )

                new[y][x] = center + alpha * laplacian

        # 작은 부동소수점 오차만 보정한다.
        for y in range(self.height):
            for x in range(self.width):
                if new[y][x] < 0 and new[y][x] > -1e-12:
                    new[y][x] = 0.0

                if new[y][x] < 0:
                    raise ArithmeticError(
                        "음수 농도가 계산되었습니다."
                    )

        self.concentration = new
        self.simulation_time += dt

        self.history.append({
            "time": self.simulation_time,
            "total_amount": self.get_total_amount(),
            "average": self.get_average_concentration(),
            "maximum": self.get_max_concentration()
        })

        return self.concentration

    def run(
        self,
        total_time: float,
        dt: Optional[float] = None
    ):
        """지정된 시간만큼 확산을 진행한다."""
        total_time = float(total_time)

        if total_time < 0 or not math.isfinite(total_time):
            raise ValueError("총 시간은 유한한 0 이상의 값이어야 합니다.")

        if total_time == 0:
            return self.concentration

        if dt is None:
            dt = self.calculate_stable_timestep()

            if not math.isfinite(dt):
                self.simulation_time += total_time
                return self.concentration

        dt = float(dt)

        if dt <= 0:
            raise ValueError("dt는 양수여야 합니다.")

        elapsed = 0.0

        while elapsed < total_time:
            current_dt = min(dt, total_time - elapsed)

            self.step(current_dt)
            elapsed += current_dt

        return self.concentration

    def get_concentration_map(self) -> List[List[float]]:
        return [
            row.copy()
            for row in self.concentration
        ]

    def get_history(self) -> List[Dict]:
        return [item.copy() for item in self.history]

    def reset(self):
        self.concentration = [
            [0.0 for _ in range(self.width)]
            for _ in range(self.height)
        ]

        self.simulation_time = 0.0
        self.history.clear()

    def to_dict(self) -> Dict:
        return {
            "width": self.width,
            "height": self.height,
            "diffusion_coefficient": self.diffusion_coefficient,
            "cell_size": self.cell_size,
            "concentration": self.get_concentration_map(),
            "simulation_time": self.simulation_time,
            "history": self.get_history()
        }

    def load_dict(self, data: Dict):
        width = self._validate_dimension(data["width"])
        height = self._validate_dimension(data["height"])

        concentration = data["concentration"]

        if len(concentration) != height:
            raise ValueError("농도 데이터의 높이가 올바르지 않습니다.")

        if any(len(row) != width for row in concentration):
            raise ValueError("농도 데이터의 너비가 올바르지 않습니다.")

        self.width = width
        self.height = height

        self.diffusion_coefficient = float(
            data.get("diffusion_coefficient", 0.1)
        )

        self.cell_size = float(data.get("cell_size", 1.0))

        if self.diffusion_coefficient < 0 or self.cell_size <= 0:
            raise ValueError("확산 계수 또는 격자 크기가 올바르지 않습니다.")

        self.concentration = [
            [float(value) for value in row]
            for row in concentration
        ]

        if any(
            not math.isfinite(value) or value < 0
            for row in self.concentration
            for value in row
        ):
            raise ValueError("농도 데이터에 잘못된 값이 있습니다.")

        self.simulation_time = float(
            data.get("simulation_time", 0.0)
        )

        self.history = [
            item.copy()
            for item in data.get("history", [])
        ]

        return self.to_dict()
