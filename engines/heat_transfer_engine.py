
import math
from typing import Dict, List, Optional


class HeatTransferEngine:
    """
    2D 격자 기반 열전도 시뮬레이션.

    Fourier 열전도 방정식을 유한차분법으로 근사한다.

    가정:
    - 균일한 물질
    - 일정한 열확산율
    - 격자 경계는 단열 경계
    - 내부 열원은 별도로 설정
    """

    def __init__(
        self,
        width: int = 50,
        height: int = 50,
        initial_temperature: float = 293.15,
        thermal_diffusivity: float = 0.01,
        cell_size: float = 1.0
    ):
        self.width = self._validate_dimension(width)
        self.height = self._validate_dimension(height)

        self.thermal_diffusivity = float(
            thermal_diffusivity
        )
        self.cell_size = float(cell_size)

        if self.thermal_diffusivity < 0:
            raise ValueError("열확산율은 음수일 수 없습니다.")

        if self.cell_size <= 0:
            raise ValueError("격자 크기는 양수여야 합니다.")

        if not math.isfinite(initial_temperature):
            raise ValueError("초기 온도가 올바르지 않습니다.")

        self.temperature = [
            [float(initial_temperature) for _ in range(self.width)]
            for _ in range(self.height)
        ]

        self.simulation_time = 0.0
        self.history: List[Dict] = []

    def _validate_dimension(self, value: int) -> int:
        value = int(value)

        if not 2 <= value <= 500:
            raise ValueError("격자 크기는 2~500이어야 합니다.")

        return value

    def set_thermal_diffusivity(self, value: float):
        value = float(value)

        if not math.isfinite(value) or value < 0:
            raise ValueError("열확산율은 유한한 0 이상의 값이어야 합니다.")

        self.thermal_diffusivity = value

    def set_temperature(
        self,
        x: int,
        y: int,
        value: float
    ):
        """특정 위치의 온도를 설정한다."""
        self._validate_position(x, y)

        value = float(value)

        if not math.isfinite(value):
            raise ValueError("온도는 유한한 값이어야 합니다.")

        self.temperature[y][x] = value

    def _validate_position(self, x: int, y: int):
        if not 0 <= x < self.width:
            raise IndexError("x 좌표가 범위를 벗어났습니다.")

        if not 0 <= y < self.height:
            raise IndexError("y 좌표가 범위를 벗어났습니다.")

    def add_heat(
        self,
        x: int,
        y: int,
        temperature_change: float,
        radius: int = 0
    ):
        """특정 영역의 온도를 변화시킨다."""
        self._validate_position(x, y)

        radius = int(radius)
        temperature_change = float(temperature_change)

        if radius < 0:
            raise ValueError("반지름은 음수일 수 없습니다.")

        if not math.isfinite(temperature_change):
            raise ValueError("온도 변화량이 올바르지 않습니다.")

        cells = []

        for cy in range(max(0, y - radius), min(self.height, y + radius + 1)):
            for cx in range(max(0, x - radius), min(self.width, x + radius + 1)):
                if math.hypot(cx - x, cy - y) <= radius:
                    cells.append((cx, cy))

        if radius == 0:
            cells = [(x, y)]

        for cx, cy in cells:
            self.temperature[cy][cx] += temperature_change

    def get_average_temperature(self) -> float:
        return (
            sum(sum(row) for row in self.temperature)
            / (self.width * self.height)
        )

    def get_max_temperature(self) -> float:
        return max(max(row) for row in self.temperature)

    def get_min_temperature(self) -> float:
        return min(min(row) for row in self.temperature)

    def calculate_stable_timestep(self) -> float:
        """2D 명시적 열전도 계산의 안정성 조건."""
        if self.thermal_diffusivity == 0:
            return float("inf")

        return (
            self.cell_size ** 2
            / (4.0 * self.thermal_diffusivity)
        )

    def step(self, dt: float):
        """열전도 방정식을 한 단계 계산한다."""
        dt = float(dt)

        if not math.isfinite(dt) or dt <= 0:
            raise ValueError("시간 간격은 양수여야 합니다.")

        if self.thermal_diffusivity == 0:
            self.simulation_time += dt
            return self.temperature

        max_dt = self.calculate_stable_timestep()

        if dt > max_dt:
            raise ValueError(
                f"안정성 조건을 초과했습니다. "
                f"허용 가능한 최대 dt: {max_dt:.6g}"
            )

        alpha = (
            self.thermal_diffusivity
            * dt
            / (self.cell_size ** 2)
        )

        old = self.temperature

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

        self.temperature = new
        self.simulation_time += dt

        self.history.append({
            "time": self.simulation_time,
            "average_temperature": self.get_average_temperature(),
            "maximum_temperature": self.get_max_temperature(),
            "minimum_temperature": self.get_min_temperature()
        })

        return self.temperature

    def run(
        self,
        total_time: float,
        dt: Optional[float] = None
    ):
        """지정된 시간 동안 열전도를 진행한다."""
        total_time = float(total_time)

        if not math.isfinite(total_time) or total_time < 0:
            raise ValueError("총 시간은 0 이상의 유한한 값이어야 합니다.")

        if total_time == 0:
            return self.temperature

        if dt is None:
            dt = self.calculate_stable_timestep()

            if not math.isfinite(dt):
                self.simulation_time += total_time
                return self.temperature

        dt = float(dt)

        if dt <= 0:
            raise ValueError("dt는 양수여야 합니다.")

        elapsed = 0.0

        while elapsed < total_time:
            current_dt = min(dt, total_time - elapsed)
            self.step(current_dt)
            elapsed += current_dt

        return self.temperature

    def get_temperature_map(self) -> List[List[float]]:
        return [
            row.copy()
            for row in self.temperature
        ]

    def get_history(self) -> List[Dict]:
        return [
            item.copy()
            for item in self.history
        ]

    def reset(
        self,
        initial_temperature: float = 293.15
    ):
        initial_temperature = float(initial_temperature)

        if not math.isfinite(initial_temperature):
            raise ValueError("초기 온도가 올바르지 않습니다.")

        self.temperature = [
            [initial_temperature for _ in range(self.width)]
            for _ in range(self.height)
        ]

        self.simulation_time = 0.0
        self.history.clear()

    def to_dict(self) -> Dict:
        return {
            "width": self.width,
            "height": self.height,
            "thermal_diffusivity": self.thermal_diffusivity,
            "cell_size": self.cell_size,
            "temperature": self.get_temperature_map(),
            "simulation_time": self.simulation_time,
            "history": self.get_history()
        }

    def load_dict(self, data: Dict):
        width = self._validate_dimension(data["width"])
        height = self._validate_dimension(data["height"])

        temperature = data["temperature"]

        if len(temperature) != height:
            raise ValueError("온도 데이터의 높이가 올바르지 않습니다.")

        if any(len(row) != width for row in temperature):
            raise ValueError("온도 데이터의 너비가 올바르지 않습니다.")

        self.width = width
        self.height = height

        self.thermal_diffusivity = float(
            data.get("thermal_diffusivity", 0.01)
        )

        self.cell_size = float(data.get("cell_size", 1.0))

        if self.thermal_diffusivity < 0 or self.cell_size <= 0:
            raise ValueError("열전도 관련 설정이 올바르지 않습니다.")

        self.temperature = [
            [float(value) for value in row]
            for row in temperature
        ]

        if any(
            not math.isfinite(value)
            for row in self.temperature
            for value in row
        ):
            raise ValueError("온도 데이터에 잘못된 값이 있습니다.")

        self.simulation_time = float(
            data.get("simulation_time", 0.0)
        )

        self.history = [
            item.copy()
            for item in data.get("history", [])
        ]

        return self.to_dict()
