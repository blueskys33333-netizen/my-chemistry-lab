
"""
MY CHEMISTRY LAB
Lab Visual Engine

실험실 물질과 도구를 시각화하기 위한 데이터 생성 엔진.
Streamlit 및 Plotly 화면에서 사용할 수 있는 형태로 변환한다.
"""

import copy
import math


class LabVisualEngine:

    CATEGORY_STYLES = {
        "material": {
            "color": "#3498db",
            "symbol": "circle"
        },
        "tool": {
            "color": "#95a5a6",
            "symbol": "square"
        },
        "particle": {
            "color": "#e67e22",
            "symbol": "circle"
        },
        "molecule": {
            "color": "#2ecc71",
            "symbol": "circle"
        },
        "atom": {
            "color": "#9b59b6",
            "symbol": "circle"
        },
        "container": {
            "color": "#1abc9c",
            "symbol": "square"
        },
        "other": {
            "color": "#7f8c8d",
            "symbol": "diamond"
        }
    }

    def __init__(self):

        self.default_zoom = 1.0
        self.minimum_zoom = 0.01
        self.maximum_zoom = 1000000.0

    # ---------------------------------
    # 숫자 검사
    # ---------------------------------

    @staticmethod
    def _number(value, name):

        if isinstance(value, bool):
            raise ValueError(f"{name}은 숫자여야 합니다.")

        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"{name}은 숫자여야 합니다.")

        if not math.isfinite(value):
            raise ValueError(f"{name}은 유효하지 않습니다.")

        return value

    # ---------------------------------
    # 카테고리 스타일
    # ---------------------------------

    def get_style(self, category):

        return copy.deepcopy(
            self.CATEGORY_STYLES.get(
                str(category).lower(),
                self.CATEGORY_STYLES["other"]
            )
        )

    # ---------------------------------
    # 물체 시각화 데이터
    # ---------------------------------

    def create_object_visual(self, obj):

        if not isinstance(obj, dict):
            raise TypeError("물체 데이터가 잘못되었습니다.")

        position = obj.get("position", {})

        x = self._number(position.get("x", 0), "x")
        y = self._number(position.get("y", 0), "y")

        category = str(obj.get("category", "other"))

        style = self.get_style(category)

        properties = copy.deepcopy(
            obj.get("properties", {})
        )

        size = self._number(
            properties.get("visual_size", 12),
            "visual_size"
        )

        if size <= 0:
            raise ValueError("시각화 크기는 0보다 커야 합니다.")

        return {
            "id": obj.get("id"),
            "name": str(obj.get("name", "Unknown")),
            "category": category,
            "x": x,
            "y": y,
            "size": size,
            "color": properties.get(
                "visual_color",
                style["color"]
            ),
            "symbol": properties.get(
                "visual_symbol",
                style["symbol"]
            ),
            "visible": bool(obj.get("visible", True)),
            "locked": bool(obj.get("locked", False)),
            "properties": properties
        }

    # ---------------------------------
    # 전체 물체 변환
    # ---------------------------------

    def create_visuals(self, objects):

        if not isinstance(objects, (list, tuple)):
            raise TypeError("물체 목록은 리스트여야 합니다.")

        visuals = []

        for obj in objects:

            if not obj.get("visible", True):
                continue

            visuals.append(
                self.create_object_visual(obj)
            )

        return visuals

    # ---------------------------------
    # 뷰포트 적용
    # ---------------------------------

    def transform_visuals(
        self,
        visuals,
        viewport=None
    ):

        viewport = viewport or {}

        center_x = self._number(
            viewport.get("x", 0),
            "viewport.x"
        )

        center_y = self._number(
            viewport.get("y", 0),
            "viewport.y"
        )

        zoom = self._number(
            viewport.get("zoom", self.default_zoom),
            "viewport.zoom"
        )

        if not self.minimum_zoom <= zoom <= self.maximum_zoom:
            raise ValueError("확대 비율이 허용 범위를 벗어났습니다.")

        result = []

        for visual in visuals:

            item = copy.deepcopy(visual)

            item["screen_x"] = (
                item["x"] - center_x
            ) * zoom

            item["screen_y"] = (
                item["y"] - center_y
            ) * zoom

            item["screen_size"] = (
                item["size"] * zoom
            )

            result.append(item)

        return result

    # ---------------------------------
    # Plotly 표시용 데이터
    # ---------------------------------

    def create_plotly_data(self, visuals):

        groups = {}

        for visual in visuals:

            category = visual["category"]

            if category not in groups:
                groups[category] = {
                    "x": [],
                    "y": [],
                    "text": [],
                    "ids": [],
                    "sizes": [],
                    "colors": [],
                    "symbols": []
                }

            group = groups[category]

            group["x"].append(visual["screen_x"])
            group["y"].append(visual["screen_y"])
            group["text"].append(visual["name"])
            group["ids"].append(visual["id"])
            group["sizes"].append(visual["screen_size"])
            group["colors"].append(visual["color"])
            group["symbols"].append(visual["symbol"])

        traces = []

        for category, data in groups.items():

            traces.append({
                "type": "scatter",
                "mode": "markers+text",
                "name": category,
                "x": data["x"],
                "y": data["y"],
                "text": data["text"],
                "customdata": data["ids"],
                "marker": {
                    "size": data["sizes"],
                    "color": data["colors"],
                    "symbol": data["symbols"]
                },
                "textposition": "top center",
                "hovertemplate": (
                    "%{text}<br>"
                    "X: %{x}<br>"
                    "Y: %{y}"
                    "<extra></extra>"
                )
            })

        return traces

    # ---------------------------------
    # 작업 공간 전체 시각화
    # ---------------------------------

    def render_workspace_data(self, workspace):

        if not isinstance(workspace, dict):
            raise TypeError("작업 공간 데이터가 잘못되었습니다.")

        objects = workspace.get("objects", {})

        if not isinstance(objects, dict):
            raise ValueError("물체 데이터가 잘못되었습니다.")

        viewport = workspace.get("viewport", {})

        object_list = list(objects.values())

        visuals = self.create_visuals(object_list)

        transformed = self.transform_visuals(
            visuals,
            viewport
        )

        traces = self.create_plotly_data(transformed)

        return {
            "lab": workspace.get("lab"),
            "traces": traces,
            "visuals": transformed,
            "grid_enabled": workspace.get(
                "grid_enabled",
                True
            ),
            "selected_object": workspace.get("selection")
        }

    # ---------------------------------
    # 화면 표시 범위 계산
    # ---------------------------------

    def calculate_bounds(self, visuals, padding=10):

        padding = self._number(padding, "padding")

        if padding < 0:
            raise ValueError("padding은 음수일 수 없습니다.")

        if not visuals:

            return {
                "x_min": -10,
                "x_max": 10,
                "y_min": -10,
                "y_max": 10
            }

        x_values = [v["screen_x"] for v in visuals]
        y_values = [v["screen_y"] for v in visuals]

        return {
            "x_min": min(x_values) - padding,
            "x_max": max(x_values) + padding,
            "y_min": min(y_values) - padding,
            "y_max": max(y_values) + padding
        }

    # ---------------------------------
    # 선택된 물체 강조
    # ---------------------------------

    def highlight_selection(self, visuals, selected_id):

        result = []

        for visual in visuals:

            item = copy.deepcopy(visual)

            item["selected"] = (
                item["id"] == selected_id
            )

            if item["selected"]:
                item["highlight_size"] = (
                    item["screen_size"] * 1.5
                )
            else:
                item["highlight_size"] = (
                    item["screen_size"]
                )

            result.append(item)

        return result


def create_lab_visual_engine():

    return LabVisualEngine()
