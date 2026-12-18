
"""
MY CHEMISTRY LAB
Visualization Helpers

시각화에 필요한 공통 보조 기능:
- 좌표 변환
- 화면 범위 계산
- 색상 관리
- 그래프 데이터 정리
- 격자 생성
- 확대 및 이동 보조
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple


# =====================================================
# 좌표 변환
# =====================================================

class CoordinateSystem:

    def __init__(
        self,
        scale: float = 1.0,
        offset_x: float = 0.0,
        offset_y: float = 0.0,
    ):
        self.scale = max(0.0001, float(scale))
        self.offset_x = float(offset_x)
        self.offset_y = float(offset_y)

    def world_to_screen(
        self,
        x: float,
        y: float,
    ) -> Tuple[float, float]:
        return (
            (float(x) - self.offset_x) * self.scale,
            (float(y) - self.offset_y) * self.scale,
        )

    def screen_to_world(
        self,
        x: float,
        y: float,
    ) -> Tuple[float, float]:
        return (
            float(x) / self.scale + self.offset_x,
            float(y) / self.scale + self.offset_y,
        )

    def set_scale(self, scale: float) -> None:
        self.scale = max(0.0001, min(float(scale), 100000.0))

    def zoom_at(
        self,
        screen_x: float,
        screen_y: float,
        factor: float,
    ) -> None:
        if factor <= 0:
            raise ValueError("확대 배율은 0보다 커야 합니다.")

        world_x, world_y = self.screen_to_world(
            screen_x,
            screen_y,
        )

        self.scale = max(
            0.0001,
            min(self.scale * factor, 100000.0),
        )

        self.offset_x = world_x - screen_x / self.scale
        self.offset_y = world_y - screen_y / self.scale

    def move(self, dx: float, dy: float) -> None:
        self.offset_x -= float(dx) / self.scale
        self.offset_y -= float(dy) / self.scale

    def reset(self) -> None:
        self.scale = 1.0
        self.offset_x = 0.0
        self.offset_y = 0.0


# =====================================================
# 화면 범위
# =====================================================

class Viewport:

    def __init__(
        self,
        width: float,
        height: float,
    ):
        self.width = max(1.0, float(width))
        self.height = max(1.0, float(height))

    def contains(
        self,
        x: float,
        y: float,
    ) -> bool:
        return (
            0 <= x <= self.width
            and 0 <= y <= self.height
        )

    def clamp(
        self,
        x: float,
        y: float,
    ) -> Tuple[float, float]:
        return (
            max(0.0, min(float(x), self.width)),
            max(0.0, min(float(y), self.height)),
        )

    def center(self) -> Tuple[float, float]:
        return self.width / 2, self.height / 2

    def bounds(self) -> Dict[str, float]:
        return {
            "left": 0.0,
            "top": 0.0,
            "right": self.width,
            "bottom": self.height,
            "width": self.width,
            "height": self.height,
        }


# =====================================================
# 색상 관리
# =====================================================

class ColorManager:

    ELEMENT_COLORS = {
        "H": "#EEEEEE",
        "C": "#424242",
        "N": "#2196F3",
        "O": "#F44336",
        "S": "#FFEB3B",
        "P": "#FF9800",
        "Cl": "#4CAF50",
        "Fe": "#795548",
        "Cu": "#B87333",
        "Al": "#B0BEC5",
    }

    PARTICLE_COLORS = {
        "proton": "#EF5350",
        "neutron": "#78909C",
        "electron": "#42A5F5",
        "photon": "#FFEB3B",
        "quark_up": "#AB47BC",
        "quark_down": "#26A69A",
    }

    STATE_COLORS = {
        "solid": "#90A4AE",
        "liquid": "#42A5F5",
        "gas": "#CE93D8",
        "plasma": "#FF7043",
    }

    STATUS_COLORS = {
        "success": "#4CAF50",
        "warning": "#FF9800",
        "error": "#F44336",
        "info": "#2196F3",
        "neutral": "#9E9E9E",
    }

    @classmethod
    def element(cls, symbol: str) -> str:
        return cls.ELEMENT_COLORS.get(
            symbol,
            "#9E9E9E",
        )

    @classmethod
    def particle(cls, particle_type: str) -> str:
        return cls.PARTICLE_COLORS.get(
            particle_type,
            "#BDBDBD",
        )

    @classmethod
    def state(cls, state: str) -> str:
        return cls.STATE_COLORS.get(
            state,
            "#9E9E9E",
        )

    @classmethod
    def status(cls, status: str) -> str:
        return cls.STATUS_COLORS.get(
            status,
            "#9E9E9E",
        )


# =====================================================
# 그래프 데이터
# =====================================================

class GraphHelper:

    @staticmethod
    def normalize(
        values: Sequence[float],
    ) -> List[float]:
        if not values:
            return []

        minimum = min(values)
        maximum = max(values)

        if maximum == minimum:
            return [0.5 for _ in values]

        return [
            (float(value) - minimum) / (maximum - minimum)
            for value in values
        ]

    @staticmethod
    def moving_average(
        values: Sequence[float],
        window: int = 3,
    ) -> List[float]:
        if window <= 0:
            raise ValueError("window는 1 이상이어야 합니다.")

        result = []

        for index in range(len(values)):
            start = max(0, index - window + 1)
            section = values[start:index + 1]

            result.append(
                sum(section) / len(section)
            )

        return result

    @staticmethod
    def create_series(
        x_values: Sequence[float],
        y_values: Sequence[float],
        label: str = "Series",
    ) -> Dict[str, Any]:
        if len(x_values) != len(y_values):
            raise ValueError("X와 Y 데이터 길이가 다릅니다.")

        return {
            "label": label,
            "data": [
                {
                    "x": float(x),
                    "y": float(y),
                }
                for x, y in zip(x_values, y_values)
            ],
        }

    @staticmethod
    def calculate_range(
        values: Sequence[float],
    ) -> Optional[Dict[str, float]]:
        if not values:
            return None

        return {
            "minimum": float(min(values)),
            "maximum": float(max(values)),
            "average": float(sum(values) / len(values)),
        }

    @staticmethod
    def derivative(
        x_values: Sequence[float],
        y_values: Sequence[float],
    ) -> List[float]:
        if len(x_values) != len(y_values):
            raise ValueError("X와 Y 데이터 길이가 다릅니다.")

        if len(x_values) < 2:
            return []

        result = []

        for index in range(1, len(x_values)):
            dx = float(x_values[index]) - float(x_values[index - 1])

            if dx == 0:
                result.append(0.0)
            else:
                dy = float(y_values[index]) - float(y_values[index - 1])
                result.append(dy / dx)

        return result


# =====================================================
# 격자 생성
# =====================================================

class GridHelper:

    @staticmethod
    def create_grid(
        width: float,
        height: float,
        spacing: float = 50.0,
    ) -> List[Dict[str, Any]]:
        if spacing <= 0:
            raise ValueError("격자 간격은 0보다 커야 합니다.")

        lines = []

        x = 0.0

        while x <= width:
            lines.append({
                "type": "line",
                "x1": x,
                "y1": 0.0,
                "x2": x,
                "y2": height,
                "color": "#263238",
                "width": 1,
            })

            x += spacing

        y = 0.0

        while y <= height:
            lines.append({
                "type": "line",
                "x1": 0.0,
                "y1": y,
                "x2": width,
                "y2": y,
                "color": "#263238",
                "width": 1,
            })

            y += spacing

        return lines


# =====================================================
# 거리 및 기하 계산
# =====================================================

class GeometryHelper:

    @staticmethod
    def distance(
        x1: float,
        y1: float,
        x2: float,
        y2: float,
    ) -> float:
        return math.hypot(
            float(x2) - float(x1),
            float(y2) - float(y1),
        )

    @staticmethod
    def midpoint(
        x1: float,
        y1: float,
        x2: float,
        y2: float,
    ) -> Tuple[float, float]:
        return (
            (float(x1) + float(x2)) / 2,
            (float(y1) + float(y2)) / 2,
        )

    @staticmethod
    def angle(
        x1: float,
        y1: float,
        x2: float,
        y2: float,
    ) -> float:
        return math.degrees(
            math.atan2(
                float(y2) - float(y1),
                float(x2) - float(x1),
            )
        )

    @staticmethod
    def rotate(
        x: float,
        y: float,
        angle_degrees: float,
        center_x: float = 0.0,
        center_y: float = 0.0,
    ) -> Tuple[float, float]:
        angle = math.radians(angle_degrees)

        dx = float(x) - center_x
        dy = float(y) - center_y

        rotated_x = (
            dx * math.cos(angle)
            - dy * math.sin(angle)
        )

        rotated_y = (
            dx * math.sin(angle)
            + dy * math.cos(angle)
        )

        return (
            rotated_x + center_x,
            rotated_y + center_y,
        )


# =====================================================
# 단위 표시
# =====================================================

class UnitFormatter:

    @staticmethod
    def temperature(value: float) -> str:
        return f"{value:.2f} °C"

    @staticmethod
    def pressure(value: float, unit: str = "atm") -> str:
        return f"{value:.4f} {unit}"

    @staticmethod
    def mass(value: float, unit: str = "g") -> str:
        return f"{value:.4f} {unit}"

    @staticmethod
    def volume(value: float, unit: str = "L") -> str:
        return f"{value:.4f} {unit}"

    @staticmethod
    def concentration(
        value: float,
        unit: str = "mol/L",
    ) -> str:
        return f"{value:.5f} {unit}"

    @staticmethod
    def energy(
        value: float,
        unit: str = "J",
    ) -> str:
        return f"{value:.4f} {unit}"

    @staticmethod
    def scientific(
        value: float,
        unit: str = "",
    ) -> str:
        return f"{value:.4e} {unit}".strip()


# =====================================================
# 데이터 패킷 정리
# =====================================================

class RenderDataHelper:

    @staticmethod
    def create_text(
        x: float,
        y: float,
        text: str,
        color: str = "#FFFFFF",
        size: int = 14,
    ) -> Dict[str, Any]:
        return {
            "type": "text",
            "x": float(x),
            "y": float(y),
            "text": str(text),
            "color": color,
            "size": max(1, int(size)),
        }

    @staticmethod
    def combine(
        *visual_groups: Sequence[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        result = []

        for group in visual_groups:
            result.extend(group)

        return result

    @staticmethod
    def validate_visual(
        visual: Dict[str, Any],
    ) -> bool:
        if not isinstance(visual, dict):
            return False

        visual_type = visual.get("type")

        allowed_types = {
            "circle",
            "line",
            "rectangle",
            "text",
            "substance",
        }

        return visual_type in allowed_types

    @classmethod
    def validate_all(
        cls,
        visuals: Sequence[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        return [
            visual
            for visual in visuals
            if cls.validate_visual(visual)
        ]


# =====================================================
# 편의 함수
# =====================================================

def create_coordinate_system(
    scale: float = 1.0,
) -> CoordinateSystem:
    return CoordinateSystem(scale=scale)


def create_viewport(
    width: float = 1000,
    height: float = 700,
) -> Viewport:
    return Viewport(width, height)


def create_grid(
    width: float = 1000,
    height: float = 700,
    spacing: float = 50,
) -> List[Dict[str, Any]]:
    return GridHelper.create_grid(
        width,
        height,
        spacing,
    )
