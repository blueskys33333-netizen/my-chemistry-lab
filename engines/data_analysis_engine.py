
"""
MY CHEMISTRY LAB
실험 데이터 분석 엔진

기능:
- 평균, 중앙값, 최빈값
- 표준편차와 분산
- 최솟값과 최댓값
- 범위와 변화율
- 시계열 데이터 분석
- 두 데이터 집합 비교
- 선형 회귀 분석
- 실험 데이터 요약
- 데이터 유효성 검사
"""

from statistics import (
    mean,
    median,
    multimode,
    pstdev,
    pvariance
)
from math import isfinite


class DataAnalysisEngine:
    """실험 측정 데이터를 분석하는 엔진"""

    def __init__(self):
        self.analysis_history = []

    # -----------------------------
    # 데이터 검사
    # -----------------------------

    def _validate_data(self, data):
        if not isinstance(data, (list, tuple)):
            raise TypeError("데이터는 리스트 또는 튜플이어야 합니다.")

        if len(data) == 0:
            raise ValueError("분석할 데이터가 없습니다.")

        values = []

        for value in data:
            if isinstance(value, bool):
                raise ValueError("참/거짓 값은 숫자 데이터로 사용할 수 없습니다.")

            try:
                number = float(value)
            except (TypeError, ValueError):
                raise ValueError(f"숫자가 아닌 데이터가 있습니다: {value}")

            if not isfinite(number):
                raise ValueError("무한대 또는 NaN 값은 사용할 수 없습니다.")

            values.append(number)

        return values

    # -----------------------------
    # 기본 통계 분석
    # -----------------------------

    def calculate_statistics(self, data):
        values = self._validate_data(data)

        result = {
            "count": len(values),
            "mean": mean(values),
            "median": median(values),
            "mode": multimode(values),
            "minimum": min(values),
            "maximum": max(values),
            "range": max(values) - min(values),
            "variance": pvariance(values),
            "standard_deviation": pstdev(values),
            "sum": sum(values)
        }

        self._record("statistics", result)

        return result

    # -----------------------------
    # 변화량 분석
    # -----------------------------

    def calculate_changes(self, data):
        values = self._validate_data(data)

        changes = []

        for index in range(1, len(values)):
            difference = values[index] - values[index - 1]

            previous = values[index - 1]

            if previous != 0:
                percentage = difference / abs(previous) * 100
            else:
                percentage = None

            changes.append({
                "from": previous,
                "to": values[index],
                "difference": difference,
                "percentage_change": percentage
            })

        result = {
            "changes": changes,
            "total_change": values[-1] - values[0],
            "first_value": values[0],
            "last_value": values[-1]
        }

        self._record("changes", result)

        return result

    # -----------------------------
    # 시계열 분석
    # -----------------------------

    def analyze_time_series(self, times, values):
        time_values = self._validate_data(times)
        data_values = self._validate_data(values)

        if len(time_values) != len(data_values):
            raise ValueError("시간 데이터와 측정 데이터의 길이가 다릅니다.")

        if len(time_values) < 2:
            raise ValueError("시계열 분석에는 최소 2개의 데이터가 필요합니다.")

        if any(
            time_values[i] <= time_values[i - 1]
            for i in range(1, len(time_values))
        ):
            raise ValueError("시간 데이터는 오름차순이어야 합니다.")

        intervals = []

        for i in range(1, len(time_values)):
            dt = time_values[i] - time_values[i - 1]
            dv = data_values[i] - data_values[i - 1]

            intervals.append({
                "start_time": time_values[i - 1],
                "end_time": time_values[i],
                "time_interval": dt,
                "value_change": dv,
                "rate": dv / dt
            })

        total_time = time_values[-1] - time_values[0]
        total_change = data_values[-1] - data_values[0]

        result = {
            "count": len(data_values),
            "start_time": time_values[0],
            "end_time": time_values[-1],
            "total_time": total_time,
            "total_change": total_change,
            "average_rate": total_change / total_time,
            "intervals": intervals,
            "statistics": self.calculate_statistics(data_values)
        }

        self._record("time_series", result)

        return result

    # -----------------------------
    # 두 실험 데이터 비교
    # -----------------------------

    def compare_datasets(self, data_a, data_b):
        a = self._validate_data(data_a)
        b = self._validate_data(data_b)

        stats_a = self.calculate_statistics(a)
        stats_b = self.calculate_statistics(b)

        result = {
            "dataset_a": stats_a,
            "dataset_b": stats_b,
            "mean_difference": stats_b["mean"] - stats_a["mean"],
            "maximum_difference": stats_b["maximum"] - stats_a["maximum"],
            "minimum_difference": stats_b["minimum"] - stats_a["minimum"],
            "standard_deviation_difference": (
                stats_b["standard_deviation"]
                - stats_a["standard_deviation"]
            )
        }

        self._record("comparison", result)

        return result

    # -----------------------------
    # 선형 회귀 분석
    # -----------------------------

    def linear_regression(self, x_data, y_data):
        x = self._validate_data(x_data)
        y = self._validate_data(y_data)

        if len(x) != len(y):
            raise ValueError("X와 Y 데이터의 길이가 다릅니다.")

        if len(x) < 2:
            raise ValueError("회귀 분석에는 최소 2개의 데이터가 필요합니다.")

        x_mean = mean(x)
        y_mean = mean(y)

        denominator = sum(
            (value - x_mean) ** 2 for value in x
        )

        if denominator == 0:
            raise ValueError("X 데이터가 모두 같아 회귀 분석을 할 수 없습니다.")

        slope = sum(
            (x[i] - x_mean) * (y[i] - y_mean)
            for i in range(len(x))
        ) / denominator

        intercept = y_mean - slope * x_mean

        predicted = [
            slope * value + intercept
            for value in x
        ]

        residual_sum = sum(
            (y[i] - predicted[i]) ** 2
            for i in range(len(y))
        )

        total_sum = sum(
            (value - y_mean) ** 2
            for value in y
        )

        r_squared = (
            1 - residual_sum / total_sum
            if total_sum != 0
            else 1.0
        )

        result = {
            "slope": slope,
            "intercept": intercept,
            "r_squared": r_squared,
            "predicted_values": predicted,
            "equation": f"y = {slope:.6g}x + {intercept:.6g}"
        }

        self._record("linear_regression", result)

        return result

    # -----------------------------
    # 데이터 요약
    # -----------------------------

    def summarize_experiment(self, experiment_name, data, unit=""):
        values = self._validate_data(data)
        stats = self.calculate_statistics(values)
        changes = self.calculate_changes(values)

        result = {
            "experiment_name": str(experiment_name),
            "unit": str(unit),
            "statistics": stats,
            "changes": changes,
            "summary": {
                "average": stats["mean"],
                "highest": stats["maximum"],
                "lowest": stats["minimum"],
                "total_change": changes["total_change"]
            }
        }

        self._record("experiment_summary", result)

        return result

    # -----------------------------
    # 기록 관리
    # -----------------------------

    def _record(self, analysis_type, result):
        self.analysis_history.append({
            "analysis_type": analysis_type,
            "result": result
        })

    def get_history(self):
        return list(self.analysis_history)

    def clear_history(self):
        self.analysis_history.clear()

    def get_history_count(self):
        return len(self.analysis_history)


def create_data_analysis_engine():
    """데이터 분석 엔진 생성"""
    return DataAnalysisEngine()

"""
MY CHEMISTRY LAB
실험 데이터 분석 엔진

기능:
- 평균, 중앙값, 최빈값
- 표준편차와 분산
- 최솟값과 최댓값
- 범위와 변화율
- 시계열 데이터 분석
- 두 데이터 집합 비교
- 선형 회귀 분석
- 실험 데이터 요약
- 데이터 유효성 검사
"""

from statistics import (
    mean,
    median,
    multimode,
    pstdev,
    pvariance
)
from math import isfinite


class DataAnalysisEngine:
    """실험 측정 데이터를 분석하는 엔진"""

    def __init__(self):
        self.analysis_history = []

    # -----------------------------
    # 데이터 검사
    # -----------------------------

    def _validate_data(self, data):
        if not isinstance(data, (list, tuple)):
            raise TypeError("데이터는 리스트 또는 튜플이어야 합니다.")

        if len(data) == 0:
            raise ValueError("분석할 데이터가 없습니다.")

        values = []

        for value in data:
            if isinstance(value, bool):
                raise ValueError("참/거짓 값은 숫자 데이터로 사용할 수 없습니다.")

            try:
                number = float(value)
            except (TypeError, ValueError):
                raise ValueError(f"숫자가 아닌 데이터가 있습니다: {value}")

            if not isfinite(number):
                raise ValueError("무한대 또는 NaN 값은 사용할 수 없습니다.")

            values.append(number)

        return values

    # -----------------------------
    # 기본 통계 분석
    # -----------------------------

    def calculate_statistics(self, data):
        values = self._validate_data(data)

        result = {
            "count": len(values),
            "mean": mean(values),
            "median": median(values),
            "mode": multimode(values),
            "minimum": min(values),
            "maximum": max(values),
            "range": max(values) - min(values),
            "variance": pvariance(values),
            "standard_deviation": pstdev(values),
            "sum": sum(values)
        }

        self._record("statistics", result)

        return result

    # -----------------------------
    # 변화량 분석
    # -----------------------------

    def calculate_changes(self, data):
        values = self._validate_data(data)

        changes = []

        for index in range(1, len(values)):
            difference = values[index] - values[index - 1]

            previous = values[index - 1]

            if previous != 0:
                percentage = difference / abs(previous) * 100
            else:
                percentage = None

            changes.append({
                "from": previous,
                "to": values[index],
                "difference": difference,
                "percentage_change": percentage
            })

        result = {
            "changes": changes,
            "total_change": values[-1] - values[0],
            "first_value": values[0],
            "last_value": values[-1]
        }

        self._record("changes", result)

        return result

    # -----------------------------
    # 시계열 분석
    # -----------------------------

    def analyze_time_series(self, times, values):
        time_values = self._validate_data(times)
        data_values = self._validate_data(values)

        if len(time_values) != len(data_values):
            raise ValueError("시간 데이터와 측정 데이터의 길이가 다릅니다.")

        if len(time_values) < 2:
            raise ValueError("시계열 분석에는 최소 2개의 데이터가 필요합니다.")

        if any(
            time_values[i] <= time_values[i - 1]
            for i in range(1, len(time_values))
        ):
            raise ValueError("시간 데이터는 오름차순이어야 합니다.")

        intervals = []

        for i in range(1, len(time_values)):
            dt = time_values[i] - time_values[i - 1]
            dv = data_values[i] - data_values[i - 1]

            intervals.append({
                "start_time": time_values[i - 1],
                "end_time": time_values[i],
                "time_interval": dt,
                "value_change": dv,
                "rate": dv / dt
            })

        total_time = time_values[-1] - time_values[0]
        total_change = data_values[-1] - data_values[0]

        result = {
            "count": len(data_values),
            "start_time": time_values[0],
            "end_time": time_values[-1],
            "total_time": total_time,
            "total_change": total_change,
            "average_rate": total_change / total_time,
            "intervals": intervals,
            "statistics": self.calculate_statistics(data_values)
        }

        self._record("time_series", result)

        return result

    # -----------------------------
    # 두 실험 데이터 비교
    # -----------------------------

    def compare_datasets(self, data_a, data_b):
        a = self._validate_data(data_a)
        b = self._validate_data(data_b)

        stats_a = self.calculate_statistics(a)
        stats_b = self.calculate_statistics(b)

        result = {
            "dataset_a": stats_a,
            "dataset_b": stats_b,
            "mean_difference": stats_b["mean"] - stats_a["mean"],
            "maximum_difference": stats_b["maximum"] - stats_a["maximum"],
            "minimum_difference": stats_b["minimum"] - stats_a["minimum"],
            "standard_deviation_difference": (
                stats_b["standard_deviation"]
                - stats_a["standard_deviation"]
            )
        }

        self._record("comparison", result)

        return result

    # -----------------------------
    # 선형 회귀 분석
    # -----------------------------

    def linear_regression(self, x_data, y_data):
        x = self._validate_data(x_data)
        y = self._validate_data(y_data)

        if len(x) != len(y):
            raise ValueError("X와 Y 데이터의 길이가 다릅니다.")

        if len(x) < 2:
            raise ValueError("회귀 분석에는 최소 2개의 데이터가 필요합니다.")

        x_mean = mean(x)
        y_mean = mean(y)

        denominator = sum(
            (value - x_mean) ** 2 for value in x
        )

        if denominator == 0:
            raise ValueError("X 데이터가 모두 같아 회귀 분석을 할 수 없습니다.")

        slope = sum(
            (x[i] - x_mean) * (y[i] - y_mean)
            for i in range(len(x))
        ) / denominator

        intercept = y_mean - slope * x_mean

        predicted = [
            slope * value + intercept
            for value in x
        ]

        residual_sum = sum(
            (y[i] - predicted[i]) ** 2
            for i in range(len(y))
        )

        total_sum = sum(
            (value - y_mean) ** 2
            for value in y
        )

        r_squared = (
            1 - residual_sum / total_sum
            if total_sum != 0
            else 1.0
        )

        result = {
            "slope": slope,
            "intercept": intercept,
            "r_squared": r_squared,
            "predicted_values": predicted,
            "equation": f"y = {slope:.6g}x + {intercept:.6g}"
        }

        self._record("linear_regression", result)

        return result

    # -----------------------------
    # 데이터 요약
    # -----------------------------

    def summarize_experiment(self, experiment_name, data, unit=""):
        values = self._validate_data(data)
        stats = self.calculate_statistics(values)
        changes = self.calculate_changes(values)

        result = {
            "experiment_name": str(experiment_name),
            "unit": str(unit),
            "statistics": stats,
            "changes": changes,
            "summary": {
                "average": stats["mean"],
                "highest": stats["maximum"],
                "lowest": stats["minimum"],
                "total_change": changes["total_change"]
            }
        }

        self._record("experiment_summary", result)

        return result

    # -----------------------------
    # 기록 관리
    # -----------------------------

    def _record(self, analysis_type, result):
        self.analysis_history.append({
            "analysis_type": analysis_type,
            "result": result
        })

    def get_history(self):
        return list(self.analysis_history)

    def clear_history(self):
        self.analysis_history.clear()

    def get_history_count(self):
        return len(self.analysis_history)


def create_data_analysis_engine():
    """데이터 분석 엔진 생성"""
    return DataAnalysisEngine()
