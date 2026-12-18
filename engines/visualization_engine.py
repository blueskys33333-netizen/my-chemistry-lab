
"""
MY CHEMISTRY LAB
Visualization Engine

역할:
- 미시세계 입자, 분자, 원자, 원자핵 시각화 데이터 생성
- 파동함수와 확률밀도 시각화 데이터 생성
- 거시세계 실험 도구와 물질 시각화 데이터 생성
- UI에서 사용할 수 있는 공통 렌더링 데이터 제공

주의:
이 파일은 시각화 데이터를 만드는 계층이며,
물리 법칙을 새롭게 계산하는 시뮬레이션 엔진은 아니다.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple


class VisualizationEngine:
    """실험실의 시각화 데이터를 관리하는 엔진."""

    def __init__(self, width: float = 1000, height: float = 700):
        self.width = float(width)
        self.height = float(height)
        self.scale = 1.0
        self.offset_x = 0.0
        self.offset_y = 0.0
        self.layers: Dict[str, List[Dict[str, Any]]] = {}

    # -------------------------------------------------
    # 공통 화면 설정
    # -------------------------------------------------

    def set_view(
        self,
        scale: Optional[float] = None,
        offset_x: Optional[float] = None,
        offset_y: Optional[float] = None,
    ) -> None:
        if scale is not None:
            self.scale = max(0.05, min(float(scale), 100000.0))

        if offset_x is not None:
            self.offset_x = float(offset_x)

        if offset_y is not None:
            self.offset_y = float(offset_y)

    def reset_view(self) -> None:
        self.scale = 1.0
        self.offset_x = 0.0
        self.offset_y = 0.0

    def world_to_screen(
        self,
        x: float,
        y: float,
    ) -> Tuple[float, float]:
        screen_x = (float(x) - self.offset_x) * self.scale
        screen_y = (float(y) - self.offset_y) * self.scale

        return screen_x, screen_y

    def screen_to_world(
        self,
        x: float,
        y: float,
    ) -> Tuple[float, float]:
        world_x = float(x) / self.scale + self.offset_x
        world_y = float(y) / self.scale + self.offset_y

        return world_x, world_y

    # -------------------------------------------------
    # 기본 도형 생성
    # -------------------------------------------------

    @staticmethod
    def circle(
        x: float,
        y: float,
        radius: float,
        color: str = "#4FC3F7",
        label: Optional[str] = None,
    ) -> Dict[str, Any]:
        return {
            "type": "circle",
            "x": float(x),
            "y": float(y),
            "radius": max(0.0, float(radius)),
            "color": color,
            "label": label,
        }

    @staticmethod
    def line(
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        color: str = "#FFFFFF",
        width: float = 2.0,
    ) -> Dict[str, Any]:
        return {
            "type": "line",
            "x1": float(x1),
            "y1": float(y1),
            "x2": float(x2),
            "y2": float(y2),
            "color": color,
            "width": max(0.1, float(width)),
        }

    @staticmethod
    def rectangle(
        x: float,
        y: float,
        width: float,
        height: float,
        color: str = "#607D8B",
        label: Optional[str] = None,
    ) -> Dict[str, Any]:
        return {
            "type": "rectangle",
            "x": float(x),
            "y": float(y),
            "width": max(0.0, float(width)),
            "height": max(0.0, float(height)),
            "color": color,
            "label": label,
        }

    # -------------------------------------------------
    # 입자 시각화
    # -------------------------------------------------

    def particles_to_visuals(
        self,
        particles: List[Any],
    ) -> List[Dict[str, Any]]:
        visuals = []

        for particle in particles:
            x = getattr(particle, "x", 0.0)
            y = getattr(particle, "y", 0.0)
            charge = getattr(particle, "charge", 0.0)
            mass = getattr(particle, "mass", 1.0)

            if charge > 0:
                color = "#FF5252"
            elif charge < 0:
                color = "#448AFF"
            else:
                color = "#B0BEC5"

            radius = max(2.0, min(12.0, math.sqrt(max(mass, 0.01)) * 3))

            visuals.append(
                self.circle(
                    x=x,
                    y=y,
                    radius=radius,
                    color=color,
                    label=getattr(particle, "name", "Particle"),
                )
            )

        return visuals

    # -------------------------------------------------
    # 분자 시각화
    # -------------------------------------------------

    def molecule_to_visuals(
        self,
        molecule: Any,
        center_x: float = 0.0,
        center_y: float = 0.0,
        scale: float = 1.0,
    ) -> List[Dict[str, Any]]:
        visuals = []

        atoms = getattr(molecule, "atoms", [])
        bonds = getattr(molecule, "bonds", [])

        atom_positions = []

        for atom in atoms:
            x = float(getattr(atom, "x", 0.0)) * scale + center_x
            y = float(getattr(atom, "y", 0.0)) * scale + center_y

            atom_positions.append((x, y))

        # 결합을 먼저 그림
        for bond in bonds:
            index_a = getattr(bond, "atom_a", None)
            index_b = getattr(bond, "atom_b", None)

            if index_a is None or index_b is None:
                continue

            if not (
                isinstance(index_a, int)
                and isinstance(index_b, int)
                and 0 <= index_a < len(atom_positions)
                and 0 <= index_b < len(atom_positions)
            ):
                continue

            x1, y1 = atom_positions[index_a]
            x2, y2 = atom_positions[index_b]

            visuals.append(
                self.line(
                    x1, y1, x2, y2,
                    color="#CFD8DC",
                    width=3,
                )
            )

        # 원자 표시
        for index, atom in enumerate(atoms):
            x, y = atom_positions[index]
            element = getattr(atom, "element", "C")

            colors = {
                "H": "#EEEEEE",
                "C": "#424242",
                "O": "#F44336",
                "N": "#2196F3",
                "S": "#FFEB3B",
                "Cl": "#4CAF50",
            }

            visuals.append(
                self.circle(
                    x,
                    y,
                    radius=8 * scale,
                    color=colors.get(element, "#9E9E9E"),
                    label=element,
                )
            )

        return visuals

    # -------------------------------------------------
    # 원자 시각화
    # -------------------------------------------------

    def atom_to_visuals(
        self,
        atom: Any,
        center_x: float = 0.0,
        center_y: float = 0.0,
        scale: float = 1.0,
    ) -> List[Dict[str, Any]]:
        visuals = []

        nucleus = getattr(atom, "nucleus", None)

        if nucleus is not None:
            protons = getattr(nucleus, "protons", 0)
            neutrons = getattr(nucleus, "neutrons", 0)

            visuals.append(
                self.circle(
                    center_x,
                    center_y,
                    radius=max(8, (protons + neutrons) * 2) * scale,
                    color="#FF7043",
                    label=f"Nucleus: {protons}p, {neutrons}n",
                )
            )

        electrons = getattr(atom, "electrons", [])

        for electron in electrons:
            x = getattr(electron, "x", 0.0)
            y = getattr(electron, "y", 0.0)

            visuals.append(
                self.circle(
                    center_x + x * scale,
                    center_y + y * scale,
                    radius=max(2, 3 * scale),
                    color="#42A5F5",
                    label="Electron",
                )
            )

        return visuals

    # -------------------------------------------------
    # 원자핵 시각화
    # -------------------------------------------------

    def nucleus_to_visuals(
        self,
        nucleus: Any,
        center_x: float = 0.0,
        center_y: float = 0.0,
        scale: float = 1.0,
    ) -> List[Dict[str, Any]]:
        visuals = []

        nucleons = getattr(nucleus, "nucleons", [])

        for index, nucleon in enumerate(nucleons):
            x = getattr(nucleon, "x", 0.0)
            y = getattr(nucleon, "y", 0.0)

            kind = getattr(nucleon, "kind", "neutron")

            color = (
                "#EF5350"
                if kind == "proton"
                else "#78909C"
            )

            visuals.append(
                self.circle(
                    center_x + x * scale,
                    center_y + y * scale,
                    radius=5 * scale,
                    color=color,
                    label=kind,
                )
            )

        return visuals

    # -------------------------------------------------
    # 파동함수 시각화
    # -------------------------------------------------

    def wavefunction_to_visuals(
        self,
        positions: List[float],
        probabilities: List[float],
        center_x: float = 0.0,
        center_y: float = 0.0,
        width: float = 500.0,
        height: float = 200.0,
    ) -> List[Dict[str, Any]]:
        if len(positions) != len(probabilities):
            raise ValueError(
                "positions와 probabilities의 길이가 같아야 합니다."
            )

        if len(positions) < 2:
            return []

        max_probability = max(
            (abs(float(value)) for value in probabilities),
            default=1.0,
        )

        if max_probability == 0:
            max_probability = 1.0

        visuals = []

        for index in range(len(positions) - 1):
            x1 = center_x + (
                float(positions[index]) * width
            )

            x2 = center_x + (
                float(positions[index + 1]) * width
            )

            y1 = center_y - (
                float(probabilities[index])
                / max_probability
                * height
            )

            y2 = center_y - (
                float(probabilities[index + 1])
                / max_probability
                * height
            )

            visuals.append(
                self.line(
                    x1, y1, x2, y2,
                    color="#AB47BC",
                    width=2,
                )
            )

        return visuals

    # -------------------------------------------------
    # 전자 확률구름 시각화
    # -------------------------------------------------

    def electron_cloud_to_visuals(
        self,
        points: List[Tuple[float, float]],
        center_x: float = 0.0,
        center_y: float = 0.0,
        scale: float = 1.0,
    ) -> List[Dict[str, Any]]:
        visuals = []

        for x, y in points:
            visuals.append(
                self.circle(
                    center_x + float(x) * scale,
                    center_y + float(y) * scale,
                    radius=max(1.0, 2.0 * scale),
                    color="#64B5F6",
                )
            )

        return visuals

    # -------------------------------------------------
    # 거시세계 실험 도구
    # -------------------------------------------------

    def beaker(
        self,
        x: float,
        y: float,
        width: float = 100,
        height: float = 150,
        liquid_level: float = 0.5,
        liquid_color: str = "#42A5F5",
    ) -> List[Dict[str, Any]]:
        liquid_level = max(0.0, min(1.0, liquid_level))

        liquid_height = height * liquid_level

        return [
            self.rectangle(
                x,
                y,
                width,
                height,
                color="#B0BEC5",
                label="Beaker",
            ),
            self.rectangle(
                x,
                y + height - liquid_height,
                width,
                liquid_height,
                color=liquid_color,
                label="Liquid",
            ),
        ]

    def test_tube(
        self,
        x: float,
        y: float,
        width: float = 35,
        height: float = 120,
        liquid_level: float = 0.4,
        liquid_color: str = "#4FC3F7",
    ) -> List[Dict[str, Any]]:
        liquid_level = max(0.0, min(1.0, liquid_level))

        return [
            self.rectangle(
                x,
                y,
                width,
                height,
                color="#CFD8DC",
                label="Test Tube",
            ),
            self.rectangle(
                x,
                y + height * (1 - liquid_level),
                width,
                height * liquid_level,
                color=liquid_color,
                label="Liquid",
            ),
        ]

    def flask(
        self,
        x: float,
        y: float,
        width: float = 120,
        height: float = 150,
        liquid_level: float = 0.4,
    ) -> List[Dict[str, Any]]:
        liquid_level = max(0.0, min(1.0, liquid_level))

        return [
            self.rectangle(
                x + width * 0.4,
                y,
                width * 0.2,
                height * 0.3,
                color="#B0BEC5",
                label="Flask Neck",
            ),
            self.circle(
                x + width / 2,
                y + height * 0.65,
                radius=width * 0.4,
                color="#B0BEC5",
                label="Flask Body",
            ),
            self.rectangle(
                x + width * 0.2,
                y + height * (1 - liquid_level),
                width * 0.6,
                height * liquid_level * 0.4,
                color="#42A5F5",
                label="Liquid",
            ),
        ]

    # -------------------------------------------------
    # 물질 시각화
    # -------------------------------------------------

    def substance_to_visual(
        self,
        substance: Dict[str, Any],
        x: float,
        y: float,
    ) -> Dict[str, Any]:
        name = substance.get("name", "Unknown")
        state = substance.get("state", "solid")

        colors = {
            "solid": "#90A4AE",
            "liquid": "#42A5F5",
            "gas": "#CE93D8",
            "plasma": "#FF7043",
        }

        return {
            "type": "substance",
            "x": float(x),
            "y": float(y),
            "name": name,
            "formula": substance.get("formula", ""),
            "state": state,
            "color": colors.get(state, "#9E9E9E"),
            "amount": substance.get("amount", 1.0),
            "unit": substance.get("unit", "mol"),
        }

    # -------------------------------------------------
    # 레이어 관리
    # -------------------------------------------------

    def set_layer(
        self,
        name: str,
        visuals: List[Dict[str, Any]],
    ) -> None:
        self.layers[name] = list(visuals)

    def get_layer(
        self,
        name: str,
    ) -> List[Dict[str, Any]]:
        return list(self.layers.get(name, []))

    def remove_layer(self, name: str) -> None:
        self.layers.pop(name, None)

    def clear_layers(self) -> None:
        self.layers.clear()

    def get_all_visuals(self) -> Dict[str, List[Dict[str, Any]]]:
        return {
            name: list(visuals)
            for name, visuals in self.layers.items()
        }

    # -------------------------------------------------
    # 전체 렌더링 패킷
    # -------------------------------------------------

    def create_render_packet(
        self,
        lab_type: str,
        visuals: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        return {
            "lab_type": lab_type,
            "canvas": {
                "width": self.width,
                "height": self.height,
                "scale": self.scale,
                "offset_x": self.offset_x,
                "offset_y": self.offset_y,
            },
            "visuals": list(visuals or []),
            "layers": self.get_all_visuals(),
            "metadata": {
                "engine": "MY CHEMISTRY LAB Visualization Engine",
                "version": "1.0",
                "coordinate_system": "2D",
            },
        }


def create_visualization_engine(
    width: float = 1000,
    height: float = 700,
) -> VisualizationEngine:
    """시각화 엔진 생성 함수."""
    return VisualizationEngine(width, height)
