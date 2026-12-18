
"""
MY CHEMISTRY LAB
Plot Engine

기능:
- 시간에 따른 실험 데이터 그래프
- 여러 데이터 계열 비교
- 온도, 압력, 농도, 에너지 그래프
- 이동 평균 및 변화율 계산
- 그래프 데이터 내보내기
- Plotly 시각화용 데이터 생성

주의:
이 엔진은 그래프 데이터를 처리한다.
실험의 물리·화학적 결과 자체를 계산하지는 않는다.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence
import math


class PlotSeries:

    def __init__(
        self,
        name: str,
        x_label: str = "시간",
        y_label: str = "값",
        x_unit: str = "s",
        y_unit: str = "",
    ):
        self.name = name
        self.x_label = x_label
        self.y_label = y_label
        self.x_unit = x_unit
        self.y_unit = y_unit

        self.x_data: List[float] = []
        self.y_data: List[float] = []

    def add_point(
        self,
        x: float,
        y: float,
    ) -> None:
        x = float(x)
        y = float(y)

        if not math.isfinite(x) or not math.isfinite(y):
            raise ValueError("그래프 데이터는 유한한 숫자여야 합니다.")

        self.x_data.append(x)
        self.y_data.append(y)

    def add_points(
        self,
        x_values: Sequence[float],
        y_values: Sequence[float],
    ) -> None:
        if len(x_values) != len(y_values):
            raise ValueError("X와 Y 데이터 길이가 다릅니다.")

        for x, y in zip(x_values, y_values):
            self.add_point(x, y)

    def clear(self) -> None:
        self.x_data.clear()
        self.y_data.clear()

    def count(self) -> int:
        return len(self.x_data)

    def get_data(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "x_label": self.x_label,
            "y_label": self.y_label,
            "x_unit": self.x_unit,
            "y_unit": self.y_unit,
            "x": list(self.x_data),
            "y": list(self.y_data),
        }

    def statistics(self) -> Dict[str, Optional[float]]:
        if not self.y_data:
            return {
                "minimum": None,
                "maximum": None,
                "average": None,
                "latest": None,
            }

        return {
            "minimum": min(self.y_data),
            "maximum": max(self.y_data),
            "average": sum(self.y_data) / len(self.y_data),
            "latest": self.y_data[-1],
        }


class PlotEngine:

    SUPPORTED_CHARTS = {
        "line",
        "scatter",
        "bar",
    }

    def __init__(self):
        self.series: Dict[str, PlotSeries] = {}
        self.chart_type = "line"
        self.title = "실험 데이터"
        self.x_axis_title = "시간 (s)"
        self.y_axis_title = "값"
        self.show_legend = True
        self.grid_enabled = True

    # -------------------------------------------------
    # 계열 관리
    # -------------------------------------------------

    def add_series(
        self,
        name: str,
        x_label: str = "시간",
        y_label: str = "값",
        x_unit: str = "s",
        y_unit: str = "",
    ) -> PlotSeries:

        if name in self.series:
            raise ValueError(f"이미 존재하는 계열입니다: {name}")

        new_series = PlotSeries(
            name=name,
            x_label=x_label,
            y_label=y_label,
            x_unit=x_unit,
            y_unit=y_unit,
        )

        self.series[name] = new_series
        return new_series

    def get_series(self, name: str) -> Optional[PlotSeries]:
        return self.series.get(name)

    def remove_series(self, name: str) -> bool:
        if name not in self.series:
            return False

        del self.series[name]
        return True

    def clear_series(self) -> None:
        self.series.clear()

    def get_series_names(self) -> List[str]:
        return list(self.series.keys())

    # -------------------------------------------------
    # 데이터 추가
    # -------------------------------------------------

    def add_point(
        self,
        series_name: str,
        x: float,
        y: float,
    ) -> None:

        if series_name not in self.series:
            self.add_series(series_name)

        self.series[series_name].add_point(x, y)

    def add_measurement(
        self,
        measurement: Dict[str, Any],
        time_value: float,
    ) -> None:

        name = measurement.get("name", "측정값")
        value = measurement.get("value")

        if value is None:
            raise ValueError("측정값에 value가 없습니다.")

        unit = measurement.get("unit", "")

        if name not in self.series:
            self.add_series(
                name,
                y_label=name,
                y_unit=unit,
            )

        self.add_point(name, time_value, value)

    def add_bulk_data(
        self,
        name: str,
        x_values: Sequence[float],
        y_values: Sequence[float],
    ) -> None:

        if name not in self.series:
            self.add_series(name)

        self.series[name].add_points(
            x_values,
            y_values,
        )

    # -------------------------------------------------
    # 그래프 설정
    # -------------------------------------------------

    def set_chart_type(self, chart_type: str) -> None:
        if chart_type not in self.SUPPORTED_CHARTS:
            raise ValueError(
                f"지원하지 않는 그래프 종류: {chart_type}"
            )

        self.chart_type = chart_type

    def set_title(self, title: str) -> None:
        self.title = str(title)

    def set_axis_titles(
        self,
        x_title: str,
        y_title: str,
    ) -> None:
        self.x_axis_title = str(x_title)
        self.y_axis_title = str(y_title)

    def set_legend(self, enabled: bool) -> None:
        self.show_legend = bool(enabled)

    def set_grid(self, enabled: bool) -> None:
        self.grid_enabled = bool(enabled)

    # -------------------------------------------------
    # 데이터 분석
    # -------------------------------------------------

    def get_statistics(self) -> Dict[str, Dict[str, Any]]:
        return {
            name: series.statistics()
            for name, series in self.series.items()
        }

    def moving_average(
        self,
        series_name: str,
        window: int = 3,
    ) -> List[float]:

        series = self.series.get(series_name)

        if series is None:
            return []

        if window <= 0:
            raise ValueError("window는 1 이상이어야 합니다.")

        result = []

        for index in range(len(series.y_data)):
            start = max(0, index - window + 1)
            values = series.y_data[start:index + 1]

            result.append(sum(values) / len(values))

        return result

    def calculate_rate(
        self,
        series_name: str,
    ) -> List[float]:

        series = self.series.get(series_name)

        if series is None:
            return []

        result = []

        for index in range(1, series.count()):
            dx = series.x_data[index] - series.x_data[index - 1]
            dy = series.y_data[index] - series.y_data[index - 1]

            if dx == 0:
                result.append(0.0)
            else:
                result.append(dy / dx)

        return result

    def compare_series(
        self,
        first_name: str,
        second_name: str,
    ) -> Dict[str, Any]:

        first = self.series.get(first_name)
        second = self.series.get(second_name)

        if first is None or second is None:
            raise ValueError("비교할 계열을 찾을 수 없습니다.")

        return {
            "first": first.get_data(),
            "second": second.get_data(),
            "first_statistics": first.statistics(),
            "second_statistics": second.statistics(),
        }

    # -------------------------------------------------
    # 그래프 데이터 생성
    # -------------------------------------------------

    def get_plot_data(self) -> Dict[str, Any]:

        datasets = []

        for name, series in self.series.items():
            datasets.append({
                "name": name,
                "x": list(series.x_data),
                "y": list(series.y_data),
                "x_unit": series.x_unit,
                "y_unit": series.y_unit,
            })

        return {
            "chart_type": self.chart_type,
            "title": self.title,
            "x_axis_title": self.x_axis_title,
            "y_axis_title": self.y_axis_title,
            "show_legend": self.show_legend,
            "grid_enabled": self.grid_enabled,
            "datasets": datasets,
        }

    # -------------------------------------------------
    # Plotly용 데이터
    # -------------------------------------------------

    def to_plotly_dict(self) -> Dict[str, Any]:

        traces = []

        for name, series in self.series.items():
            traces.append({
                "type": self.chart_type,
                "name": name,
                "x": list(series.x_data),
                "y": list(series.y_data),
            })

        return {
            "data": traces,
            "layout": {
                "title": self.title,
                "xaxis": {
                    "title": self.x_axis_title,
                    "showgrid": self.grid_enabled,
                },
                "yaxis": {
                    "title": self.y_axis_title,
                    "showgrid": self.grid_enabled,
                },
                "showlegend": self.show_legend,
            },
        }

    # -------------------------------------------------
    # CSV용 데이터
    # -------------------------------------------------

    def to_csv_rows(self) -> List[Dict[str, Any]]:

        rows = []

        for name, series in self.series.items():
            for x, y in zip(series.x_data, series.y_data):
                rows.append({
                    "series": name,
                    "x": x,
                    "y": y,
                    "x_unit": series.x_unit,
                    "y_unit": series.y_unit,
                })

        return rows

    # -------------------------------------------------
    # 전체 초기화
    # -------------------------------------------------

    def reset(self) -> None:
        self.series.clear()
        self.chart_type = "line"
        self.title = "실험 데이터"
        self.x_axis_title = "시간 (s)"
        self.y_axis_title = "값"
        self.show_legend = True
        self.grid_enabled = True


def create_plot_engine() -> PlotEngine:
    return PlotEngine()
