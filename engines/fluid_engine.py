
"""
MY CHEMISTRY LAB
Fluid Engine

2D 격자 기반 교육용 유체 흐름 엔진.

포함 기능:
- 2차원 속도장
- 압력장
- 유체 밀도장
- 점성에 의한 운동량 확산
- 유체 이류(advection)
- 외부 힘 적용
- 장애물 설정
- 경계 조건
- 시간 업데이트
- 상태 저장 및 불러오기

주의:
실제 CFD(전산유체역학)의 완전한 해석기가 아니다.
비압축성 유체를 단순화한 교육용 근사 모델이다.
"""

from dataclasses import dataclass
from typing import Dict, Optional, Tuple
import math


@dataclass
class FluidConfig:
    width: int = 40
    height: int = 30
    viscosity: float = 0.08
    density: float = 1.0
    diffusion: float = 0.0
    dt: float = 0.05

    def validate(self):
        if self.width < 3 or self.height < 3:
            raise ValueError("격자 크기는 최소 3x3이어야 합니다.")

        if self.viscosity < 0:
            raise ValueError("점성은 0 이상이어야 합니다.")

        if self.density <= 0:
            raise ValueError("밀도는 0보다 커야 합니다.")

        if self.diffusion < 0:
            raise ValueError("확산 계수는 0 이상이어야 합니다.")

        if self.dt <= 0:
            raise ValueError("시간 간격은 0보다 커야 합니다.")


class FluidEngine:
    """
    2차원 유체 엔진.

    u: x 방향 속도
    v: y 방향 속도
    pressure: 압력장
    density_field: 밀도장
    """

    def __init__(self, config: Optional[FluidConfig] = None):
        self.config = config or FluidConfig()
        self.config.validate()

        self.width = self.config.width
        self.height = self.config.height

        self.u = self._grid(0.0)
        self.v = self._grid(0.0)

        self.u_next = self._grid(0.0)
        self.v_next = self._grid(0.0)

        self.pressure = self._grid(0.0)
        self.density_field = self._grid(
            self.config.density
        )

        self.obstacles = [
            [False for _ in range(self.width)]
            for _ in range(self.height)
        ]

        self.time = 0.0
        self.step_count = 0

    def _grid(self, value):
        return [
            [float(value) for _ in range(self.width)]
            for _ in range(self.height)
        ]

    def _inside(self, x, y):
        return (
            0 <= x < self.width
            and 0 <= y < self.height
        )

    def _is_fluid(self, x, y):
        return (
            self._inside(x, y)
            and not self.obstacles[y][x]
        )

    def _clamp(self, value, low, high):
        return max(low, min(high, value))

    def reset(self):
        """모든 유체 상태 초기화."""

        self.u = self._grid(0.0)
        self.v = self._grid(0.0)
        self.u_next = self._grid(0.0)
        self.v_next = self._grid(0.0)
        self.pressure = self._grid(0.0)

        self.density_field = self._grid(
            self.config.density
        )

        self.time = 0.0
        self.step_count = 0

    def set_velocity(self, x, y, vx, vy):
        """특정 격자 위치에 속도 부여."""

        if not self._is_fluid(x, y):
            return False

        self.u[y][x] = float(vx)
        self.v[y][x] = float(vy)

        return True

    def add_force(self, x, y, fx, fy):
        """특정 위치에 외부 힘 적용."""

        if not self._is_fluid(x, y):
            return False

        dt = self.config.dt
        density = self.density_field[y][x]

        if density <= 0:
            return False

        self.u[y][x] += fx / density * dt
        self.v[y][x] += fy / density * dt

        return True

    def add_obstacle(self, x, y, radius=1):
        """원형 장애물 추가."""

        if radius < 0:
            raise ValueError("반지름은 0 이상이어야 합니다.")

        for gy in range(
            max(0, y - radius),
            min(self.height, y + radius + 1)
        ):
            for gx in range(
                max(0, x - radius),
                min(self.width, x + radius + 1)
            ):
                if (
                    (gx - x) ** 2
                    + (gy - y) ** 2
                    <= radius ** 2
                ):
                    self.obstacles[gy][gx] = True
                    self.u[gy][gx] = 0.0
                    self.v[gy][gx] = 0.0

    def remove_obstacles(self):
        """모든 장애물 제거."""

        self.obstacles = [
            [False for _ in range(self.width)]
            for _ in range(self.height)
        ]

    def _sample(self, grid, x, y):
        """격자 사이의 값을 쌍선형 보간."""

        x = self._clamp(x, 0, self.width - 1)
        y = self._clamp(y, 0, self.height - 1)

        x0 = int(math.floor(x))
        y0 = int(math.floor(y))

        x1 = min(x0 + 1, self.width - 1)
        y1 = min(y0 + 1, self.height - 1)

        sx = x - x0
        sy = y - y0

        a = grid[y0][x0] * (1 - sx) + grid[y0][x1] * sx
        b = grid[y1][x0] * (1 - sx) + grid[y1][x1] * sx

        return a * (1 - sy) + b * sy

    def _diffuse(self, source, viscosity):
        """점성에 의한 속도 확산."""

        if viscosity <= 0:
            return [
                row[:]
                for row in source
            ]

        result = [
            row[:]
            for row in source
        ]

        alpha = min(
            viscosity * self.config.dt,
            0.20
        )

        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):

                if not self._is_fluid(x, y):
                    continue

                neighbors = []

                for nx, ny in (
                    (x - 1, y),
                    (x + 1, y),
                    (x, y - 1),
                    (x, y + 1)
                ):
                    if self._is_fluid(nx, ny):
                        neighbors.append(source[ny][nx])

                if neighbors:
                    average = sum(neighbors) / len(neighbors)

                    result[y][x] = (
                        source[y][x] * (1 - alpha)
                        + average * alpha
                    )

        return result

    def _advect(self, source, u, v):
        """속도장에 따른 물리량 이동."""

        result = self._grid(0.0)
        dt = self.config.dt

        for y in range(self.height):
            for x in range(self.width):

                if not self._is_fluid(x, y):
                    continue

                back_x = x - u[y][x] * dt
                back_y = y - v[y][x] * dt

                back_x = self._clamp(
                    back_x, 0, self.width - 1
                )

                back_y = self._clamp(
                    back_y, 0, self.height - 1
                )

                result[y][x] = self._sample(
                    source,
                    back_x,
                    back_y
                )

        return result

    def _apply_boundaries(self):
        """벽과 장애물에서의 속도 처리."""

        for y in range(self.height):
            for x in range(self.width):

                if self.obstacles[y][x]:
                    self.u[y][x] = 0.0
                    self.v[y][x] = 0.0
                    continue

                if x == 0 or x == self.width - 1:
                    self.u[y][x] = 0.0

                if y == 0 or y == self.height - 1:
                    self.v[y][x] = 0.0

    def _calculate_pressure(self):
        """
        속도장의 발산을 줄이기 위한
        단순 압력 보정 단계.
        """

        divergence = self._grid(0.0)
        pressure = self._grid(0.0)

        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):

                if not self._is_fluid(x, y):
                    continue

                du = (
                    self.u[y][x + 1]
                    - self.u[y][x - 1]
                ) * 0.5

                dv = (
                    self.v[y + 1][x]
                    - self.v[y - 1][x]
                ) * 0.5

                divergence[y][x] = du + dv

        # Jacobi 반복법
        for _ in range(30):
            new_pressure = [
                row[:]
                for row in pressure
            ]

            for y in range(1, self.height - 1):
                for x in range(1, self.width - 1):

                    if not self._is_fluid(x, y):
                        continue

                    neighbors = []

                    for nx, ny in (
                        (x - 1, y),
                        (x + 1, y),
                        (x, y - 1),
                        (x, y + 1)
                    ):
                        if self._is_fluid(nx, ny):
                            neighbors.append(
                                pressure[ny][nx]
                            )

                    if not neighbors:
                        continue

                    new_pressure[y][x] = (
                        sum(neighbors)
                        - divergence[y][x]
                    ) / len(neighbors)

            pressure = new_pressure

        self.pressure = pressure

        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):

                if not self._is_fluid(x, y):
                    continue

                left = pressure[y][x - 1]
                right = pressure[y][x + 1]
                top = pressure[y - 1][x]
                bottom = pressure[y + 1][x]

                self.u[y][x] -= (
                    right - left
                ) * 0.5

                self.v[y][x] -= (
                    bottom - top
                ) * 0.5

    def step(self, steps=1):
        """유체 시뮬레이션 시간 업데이트."""

        if steps < 1:
            raise ValueError("steps는 1 이상이어야 합니다.")

        for _ in range(steps):

            self._apply_boundaries()

            # 점성 확산
            self.u = self._diffuse(
                self.u,
                self.config.viscosity
            )

            self.v = self._diffuse(
                self.v,
                self.config.viscosity
            )

            # 유체 이동
            self.u = self._advect(
                self.u,
                self.u,
                self.v
            )

            self.v = self._advect(
                self.v,
                self.u,
                self.v
            )

            # 압력 보정
            self._calculate_pressure()

            self._apply_boundaries()

            self.time += self.config.dt
            self.step_count += 1

    def get_velocity(self, x, y):
        if not self._inside(x, y):
            raise IndexError("격자 범위를 벗어났습니다.")

        return {
            "vx": self.u[y][x],
            "vy": self.v[y][x],
            "speed": math.sqrt(
                self.u[y][x] ** 2
                + self.v[y][x] ** 2
            )
        }

    def get_speed_field(self):
        return [
            [
                math.sqrt(
                    self.u[y][x] ** 2
                    + self.v[y][x] ** 2
                )
                for x in range(self.width)
            ]
            for y in range(self.height)
        ]

    def get_state(self):
        """현재 유체 상태 반환."""

        return {
            "width": self.width,
            "height": self.height,
            "time": self.time,
            "step_count": self.step_count,
            "u": [
                row[:]
                for row in self.u
            ],
            "v": [
                row[:]
                for row in self.v
            ],
            "pressure": [
                row[:]
                for row in self.pressure
            ],
            "density_field": [
                row[:]
                for row in self.density_field
            ],
            "obstacles": [
                row[:]
                for row in self.obstacles
            ]
        }

    def load_state(self, state):
        """저장된 유체 상태 불러오기."""

        if (
            state.get("width") != self.width
            or state.get("height") != self.height
        ):
            raise ValueError("격자 크기가 일치하지 않습니다.")

        for name in (
            "u",
            "v",
            "pressure",
            "density_field",
            "obstacles"
        ):
            grid = state.get(name)

            if (
                not isinstance(grid, list)
                or len(grid) != self.height
                or any(
                    not isinstance(row, list)
                    or len(row) != self.width
                    for row in grid
                )
            ):
                raise ValueError(
                    f"{name} 격자 데이터가 올바르지 않습니다."
                )

        self.u = [
            [float(value) for value in row]
            for row in state["u"]
        ]

        self.v = [
            [float(value) for value in row]
            for row in state["v"]
        ]

        self.pressure = [
            [float(value) for value in row]
            for row in state["pressure"]
        ]

        self.density_field = [
            [float(value) for value in row]
            for row in state["density_field"]
        ]

        self.obstacles = [
            [bool(value) for value in row]
            for row in state["obstacles"]
        ]

        self.time = float(state.get("time", 0.0))
        self.step_count = int(
            state.get("step_count", 0)
        )

    def get_statistics(self):
        """전체 유체 상태 통계."""

        speeds = [
            speed
            for row in self.get_speed_field()
            for speed in row
        ]

        fluid_speeds = []

        for y in range(self.height):
            for x in range(self.width):
                if self._is_fluid(x, y):
                    fluid_speeds.append(
                        speeds[y * self.width + x]
                    )

        if not fluid_speeds:
            return {
                "time": self.time,
                "average_speed": 0.0,
                "maximum_speed": 0.0,
                "fluid_cells": 0
            }

        return {
            "time": self.time,
            "average_speed": (
                sum(fluid_speeds)
                / len(fluid_speeds)
            ),
            "maximum_speed": max(fluid_speeds),
            "fluid_cells": len(fluid_speeds),
            "obstacle_cells": sum(
                sum(1 for cell in row if cell)
                for row in self.obstacles
            )
        }


def create_fluid_engine(
    width=40,
    height=30,
    viscosity=0.08,
    density=1.0,
    dt=0.05
):
    """유체 엔진 생성 함수."""

    config = FluidConfig(
        width=width,
        height=height,
        viscosity=viscosity,
        density=density,
        dt=dt
    )

    return FluidEngine(config)
