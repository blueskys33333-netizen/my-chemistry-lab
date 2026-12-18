
import csv
import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional


class ExperimentExporter:
    """
    실험 데이터를 CSV 및 JSON 형식으로 내보내는 클래스.

    과학 계산은 수행하지 않으며,
    실험 기록과 그래프 데이터를 파일로 변환한다.
    """

    def __init__(self, export_directory: str = "exports"):
        self.export_directory = export_directory
        os.makedirs(self.export_directory, exist_ok=True)

    def _timestamp(self) -> str:
        return datetime.now().strftime("%Y%m%d_%H%M%S")

    def _normalize(self, data: Any) -> Any:
        """객체를 JSON으로 저장 가능한 형태로 변환한다."""
        if hasattr(data, "to_dict") and callable(data.to_dict):
            return self._normalize(data.to_dict())

        if isinstance(data, dict):
            return {
                str(key): self._normalize(value)
                for key, value in data.items()
            }

        if isinstance(data, (list, tuple)):
            return [self._normalize(item) for item in data]

        if isinstance(data, (str, int, float, bool)) or data is None:
            return data

        return str(data)

    def export_json(
        self,
        data: Any,
        filename: Optional[str] = None
    ) -> str:
        """데이터를 JSON 파일로 저장한다."""
        if filename is None:
            filename = f"experiment_{self._timestamp()}.json"

        if not filename.endswith(".json"):
            filename += ".json"

        path = os.path.join(self.export_directory, filename)
        normalized = self._normalize(data)

        with open(path, "w", encoding="utf-8") as file:
            json.dump(
                normalized,
                file,
                ensure_ascii=False,
                indent=4
            )

        return path

    def export_csv(
        self,
        rows: List[Dict[str, Any]],
        filename: Optional[str] = None
    ) -> str:
        """표 형태의 데이터를 CSV 파일로 저장한다."""
        if filename is None:
            filename = f"experiment_{self._timestamp()}.csv"

        if not filename.endswith(".csv"):
            filename += ".csv"

        path = os.path.join(self.export_directory, filename)

        if not rows:
            fieldnames = []
        else:
            fieldnames = list(
                dict.fromkeys(
                    key
                    for row in rows
                    for key in row.keys()
                )
            )

        with open(
            path,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            if fieldnames:
                writer = csv.DictWriter(
                    file,
                    fieldnames=fieldnames,
                    extrasaction="ignore"
                )
                writer.writeheader()
                writer.writerows(rows)

        return path

    def export_experiment(
        self,
        experiment_data: Dict[str, Any],
        filename_prefix: str = "experiment"
    ) -> Dict[str, str]:
        """하나의 실험을 JSON과 CSV로 함께 내보낸다."""
        timestamp = self._timestamp()
        normalized = self._normalize(experiment_data)

        json_path = self.export_json(
            normalized,
            f"{filename_prefix}_{timestamp}.json"
        )

        csv_rows = self._extract_rows(normalized)

        csv_path = self.export_csv(
            csv_rows,
            f"{filename_prefix}_{timestamp}.csv"
        )

        return {
            "json": json_path,
            "csv": csv_path
        }

    def _extract_rows(self, data: Any) -> List[Dict[str, Any]]:
        """실험 데이터에서 CSV로 변환할 행을 추출한다."""
        if isinstance(data, list):
            return [
                item if isinstance(item, dict) else {"value": item}
                for item in data
            ]

        if not isinstance(data, dict):
            return [{"value": data}]

        for key in (
            "measurements",
            "records",
            "events",
            "data",
            "rows"
        ):
            value = data.get(key)

            if isinstance(value, list):
                return [
                    item if isinstance(item, dict) else {"value": item}
                    for item in value
                ]

        return [
            {"field": key, "value": value}
            for key, value in data.items()
        ]

    def load_json(self, filepath: str) -> Any:
        """JSON 실험 파일을 읽는다."""
        with open(filepath, "r", encoding="utf-8") as file:
            return json.load(file)

    def get_export_directory(self) -> str:
        """내보내기 폴더 경로를 반환한다."""
        return os.path.abspath(self.export_directory)
