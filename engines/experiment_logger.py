
"""
MY CHEMISTRY LAB
Experiment Logger

기능:
- 실험 기록 생성
- 물질 추가 및 제거 기록
- 환경 변화 기록
- 측정 결과 기록
- 시간순 이벤트 저장
- JSON 내보내기 및 불러오기
- 실험 요약 생성
"""

from __future__ import annotations

import json
import uuid

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


class ExperimentLogger:

    VERSION = "1.0"

    def __init__(
        self,
        experiment_name: str = "새 실험",
        description: str = "",
    ):
        self.experiment_id = str(uuid.uuid4())
        self.experiment_name = experiment_name
        self.description = description

        self.created_at = self._now()
        self.updated_at = self.created_at

        self.events: List[Dict[str, Any]] = []
        self.measurements: List[Dict[str, Any]] = []
        self.notes: List[Dict[str, Any]] = []

        self.metadata: Dict[str, Any] = {}

        self.running = False
        self.paused = False

    # -------------------------------------------------
    # 시간 관리
    # -------------------------------------------------

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()

    def _update_time(self) -> None:
        self.updated_at = self._now()

    # -------------------------------------------------
    # 실험 기본 정보
    # -------------------------------------------------

    def rename(self, name: str) -> None:
        if not name.strip():
            raise ValueError("실험 이름을 입력해야 합니다.")

        self.experiment_name = name.strip()
        self._update_time()

    def set_description(self, description: str) -> None:
        self.description = str(description)
        self._update_time()

    def set_metadata(
        self,
        key: str,
        value: Any,
    ) -> None:
        self.metadata[key] = value
        self._update_time()

    def get_metadata(self, key: str) -> Any:
        return self.metadata.get(key)

    # -------------------------------------------------
    # 실험 상태
    # -------------------------------------------------

    def start(self) -> None:
        if self.running and not self.paused:
            return

        self.running = True
        self.paused = False

        self.log_event(
            "experiment_started",
            "실험을 시작했습니다.",
        )

    def pause(self) -> None:
        if not self.running or self.paused:
            return

        self.paused = True

        self.log_event(
            "experiment_paused",
            "실험을 일시정지했습니다.",
        )

    def resume(self) -> None:
        if not self.running or not self.paused:
            return

        self.paused = False

        self.log_event(
            "experiment_resumed",
            "실험을 다시 시작했습니다.",
        )

    def stop(self) -> None:
        if not self.running:
            return

        self.running = False
        self.paused = False

        self.log_event(
            "experiment_stopped",
            "실험을 종료했습니다.",
        )

    # -------------------------------------------------
    # 이벤트 기록
    # -------------------------------------------------

    def log_event(
        self,
        event_type: str,
        message: str,
        data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:

        event = {
            "id": str(uuid.uuid4()),
            "timestamp": self._now(),
            "type": event_type,
            "message": message,
            "data": data or {},
        }

        self.events.append(event)
        self._update_time()

        return event

    def log_action(
        self,
        action: str,
        details: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        return self.log_event(
            "user_action",
            action,
            details,
        )

    # -------------------------------------------------
    # 물질 기록
    # -------------------------------------------------

    def log_material_added(
        self,
        material_id: str,
        amount: float,
        unit: str = "mol",
        details: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:

        data = {
            "material_id": material_id,
            "amount": float(amount),
            "unit": unit,
        }

        if details:
            data.update(details)

        return self.log_event(
            "material_added",
            f"물질 추가: {material_id}",
            data,
        )

    def log_material_removed(
        self,
        material_id: str,
        amount: float,
        unit: str = "mol",
    ) -> Dict[str, Any]:

        return self.log_event(
            "material_removed",
            f"물질 제거: {material_id}",
            {
                "material_id": material_id,
                "amount": float(amount),
                "unit": unit,
            },
        )

    # -------------------------------------------------
    # 환경 변화 기록
    # -------------------------------------------------

    def log_environment_change(
        self,
        parameter: str,
        old_value: Any,
        new_value: Any,
        unit: str = "",
    ) -> Dict[str, Any]:

        return self.log_event(
            "environment_changed",
            f"{parameter} 변경",
            {
                "parameter": parameter,
                "old_value": old_value,
                "new_value": new_value,
                "unit": unit,
            },
        )

    # -------------------------------------------------
    # 측정값 기록
    # -------------------------------------------------

    def log_measurement(
        self,
        name: str,
        value: float,
        unit: str = "",
        instrument: str = "",
        details: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:

        measurement = {
            "id": str(uuid.uuid4()),
            "timestamp": self._now(),
            "name": name,
            "value": float(value),
            "unit": unit,
            "instrument": instrument,
            "details": details or {},
        }

        self.measurements.append(measurement)

        self.log_event(
            "measurement",
            f"측정: {name}",
            measurement,
        )

        return measurement

    def get_measurements(
        self,
        name: Optional[str] = None,
    ) -> List[Dict[str, Any]]:

        if name is None:
            return list(self.measurements)

        return [
            item
            for item in self.measurements
            if item["name"] == name
        ]

    # -------------------------------------------------
    # 메모
    # -------------------------------------------------

    def add_note(
        self,
        content: str,
        title: str = "메모",
    ) -> Dict[str, Any]:

        note = {
            "id": str(uuid.uuid4()),
            "timestamp": self._now(),
            "title": title,
            "content": content,
        }

        self.notes.append(note)
        self._update_time()

        return note

    def edit_note(
        self,
        note_id: str,
        content: str,
    ) -> bool:

        for note in self.notes:
            if note["id"] == note_id:
                note["content"] = content
                note["updated_at"] = self._now()
                self._update_time()
                return True

        return False

    def delete_note(self, note_id: str) -> bool:
        original_count = len(self.notes)

        self.notes = [
            note
            for note in self.notes
            if note["id"] != note_id
        ]

        changed = len(self.notes) != original_count

        if changed:
            self._update_time()

        return changed

    # -------------------------------------------------
    # 이벤트 검색
    # -------------------------------------------------

    def get_events(
        self,
        event_type: Optional[str] = None,
    ) -> List[Dict[str, Any]]:

        if event_type is None:
            return list(self.events)

        return [
            event
            for event in self.events
            if event["type"] == event_type
        ]

    def search_events(
        self,
        keyword: str,
    ) -> List[Dict[str, Any]]:

        keyword = keyword.lower().strip()

        return [
            event
            for event in self.events
            if keyword in event["message"].lower()
            or keyword in event["type"].lower()
        ]

    # -------------------------------------------------
    # 실험 요약
    # -------------------------------------------------

    def get_summary(self) -> Dict[str, Any]:

        event_counts: Dict[str, int] = {}

        for event in self.events:
            event_type = event["type"]

            event_counts[event_type] = (
                event_counts.get(event_type, 0) + 1
            )

        return {
            "experiment_id": self.experiment_id,
            "experiment_name": self.experiment_name,
            "description": self.description,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "running": self.running,
            "paused": self.paused,
            "event_count": len(self.events),
            "measurement_count": len(self.measurements),
            "note_count": len(self.notes),
            "event_counts": event_counts,
        }

    # -------------------------------------------------
    # 전체 데이터 내보내기
    # -------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:

        return {
            "version": self.VERSION,
            "experiment_id": self.experiment_id,
            "experiment_name": self.experiment_name,
            "description": self.description,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "running": self.running,
            "paused": self.paused,
            "events": self.events,
            "measurements": self.measurements,
            "notes": self.notes,
            "metadata": self.metadata,
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(
            self.to_dict(),
            ensure_ascii=False,
            indent=indent,
        )

    # -------------------------------------------------
    # 파일 저장
    # -------------------------------------------------

    def save(self, filepath: str) -> None:

        with open(
            filepath,
            "w",
            encoding="utf-8",
        ) as file:

            file.write(self.to_json())

    # -------------------------------------------------
    # 데이터 불러오기
    # -------------------------------------------------

    @classmethod
    def from_dict(
        cls,
        data: Dict[str, Any],
    ) -> "ExperimentLogger":

        logger = cls(
            experiment_name=data.get(
                "experiment_name",
                "불러온 실험",
            ),
            description=data.get("description", ""),
        )

        logger.experiment_id = data.get(
            "experiment_id",
            logger.experiment_id,
        )

        logger.created_at = data.get(
            "created_at",
            logger.created_at,
        )

        logger.updated_at = data.get(
            "updated_at",
            logger.updated_at,
        )

        logger.running = bool(data.get("running", False))
        logger.paused = bool(data.get("paused", False))

        logger.events = data.get("events", [])
        logger.measurements = data.get("measurements", [])
        logger.notes = data.get("notes", [])
        logger.metadata = data.get("metadata", {})

        return logger

    @classmethod
    def load(cls, filepath: str) -> "ExperimentLogger":

        with open(
            filepath,
            "r",
            encoding="utf-8",
        ) as file:

            data = json.load(file)

        return cls.from_dict(data)

    # -------------------------------------------------
    # 기록 초기화
    # -------------------------------------------------

    def clear_records(self) -> None:
        self.events.clear()
        self.measurements.clear()
        self.notes.clear()

        self._update_time()


def create_experiment_logger(
    name: str = "새 실험",
    description: str = "",
) -> ExperimentLogger:

    return ExperimentLogger(
        experiment_name=name,
        description=description,
    )
