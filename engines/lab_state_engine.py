
"""
MY CHEMISTRY LAB
Lab State Engine

전체 실험실의 현재 상태를 통합 관리한다.
"""

import copy
import time


class LabStateEngine:

    VALID_LABS = ("micro", "macro")

    VALID_STATUSES = (
        "idle",
        "running",
        "paused",
        "stopped",
        "error"
    )

    VALID_SPEEDS = (0.25, 1.0, 2.0, 5.0, 10.0)

    def __init__(self):

        self.state = {
            "active_lab": "micro",
            "simulation_status": "idle",
            "simulation_speed": 1.0,
            "selected_object": None,
            "selected_experiment": None,
            "environment": {
                "temperature": 298.15,
                "pressure": 101325.0,
                "volume": 1.0,
                "concentration": 1.0
            },
            "settings": {
                "grid_enabled": True,
                "show_labels": True,
                "show_measurements": True,
                "auto_save": True
            },
            "simulation_time": 0.0,
            "created_at": time.time(),
            "updated_at": time.time(),
            "events": []
        }

    # ---------------------------------
    # 내부 유틸리티
    # ---------------------------------

    def _update_time(self):

        self.state["updated_at"] = time.time()

    def _add_event(self, event_type, details=None):

        self.state["events"].append({
            "type": event_type,
            "details": copy.deepcopy(details or {}),
            "timestamp": time.time()
        })

        if len(self.state["events"]) > 500:
            self.state["events"].pop(0)

        self._update_time()

    # ---------------------------------
    # 실험실 선택
    # ---------------------------------

    def set_active_lab(self, lab):

        lab = str(lab).lower()

        if lab not in self.VALID_LABS:
            raise ValueError("실험실은 micro 또는 macro여야 합니다.")

        previous = self.state["active_lab"]

        self.state["active_lab"] = lab

        self._add_event(
            "lab_changed",
            {
                "previous": previous,
                "current": lab
            }
        )

        return lab

    def get_active_lab(self):

        return self.state["active_lab"]

    # ---------------------------------
    # 시뮬레이션 상태
    # ---------------------------------

    def set_simulation_status(self, status):

        status = str(status).lower()

        if status not in self.VALID_STATUSES:
            raise ValueError("올바르지 않은 시뮬레이션 상태입니다.")

        previous = self.state["simulation_status"]

        self.state["simulation_status"] = status

        self._add_event(
            "simulation_status_changed",
            {
                "previous": previous,
                "current": status
            }
        )

        return status

    def start_simulation(self):

        if self.state["simulation_status"] == "running":
            return False

        self.set_simulation_status("running")

        return True

    def pause_simulation(self):

        if self.state["simulation_status"] != "running":
            return False

        self.set_simulation_status("paused")

        return True

    def stop_simulation(self):

        self.set_simulation_status("stopped")

        self.state["simulation_time"] = 0.0

        self._add_event("simulation_reset")

        return True

    def reset_simulation(self):

        self.state["simulation_time"] = 0.0

        self.set_simulation_status("idle")

        self._add_event("simulation_reset")

        return True

    # ---------------------------------
    # 배속
    # ---------------------------------

    def set_simulation_speed(self, speed):

        if isinstance(speed, bool):
            raise ValueError("배속은 숫자여야 합니다.")

        try:
            speed = float(speed)
        except (TypeError, ValueError):
            raise ValueError("배속은 숫자여야 합니다.")

        if speed not in self.VALID_SPEEDS:
            raise ValueError(
                f"지원하는 배속: {self.VALID_SPEEDS}"
            )

        self.state["simulation_speed"] = speed

        self._add_event(
            "simulation_speed_changed",
            {"speed": speed}
        )

        return speed

    # ---------------------------------
    # 시뮬레이션 시간
    # ---------------------------------

    def advance_simulation_time(self, delta_time):

        if isinstance(delta_time, bool):
            raise ValueError("시간은 숫자여야 합니다.")

        try:
            delta_time = float(delta_time)
        except (TypeError, ValueError):
            raise ValueError("시간은 숫자여야 합니다.")

        if delta_time < 0:
            raise ValueError("시간은 음수일 수 없습니다.")

        if self.state["simulation_status"] != "running":
            return self.state["simulation_time"]

        actual_delta = (
            delta_time * self.state["simulation_speed"]
        )

        self.state["simulation_time"] += actual_delta

        self._update_time()

        return self.state["simulation_time"]

    # ---------------------------------
    # 선택 물체
    # ---------------------------------

    def set_selected_object(self, object_id):

        self.state["selected_object"] = object_id

        self._add_event(
            "object_selected",
            {"object_id": object_id}
        )

        return object_id

    def clear_selected_object(self):

        self.state["selected_object"] = None

        self._add_event("object_deselected")

    # ---------------------------------
    # 실험 선택
    # ---------------------------------

    def set_selected_experiment(self, experiment_id):

        self.state["selected_experiment"] = experiment_id

        self._add_event(
            "experiment_selected",
            {"experiment_id": experiment_id}
        )

        return experiment_id

    # ---------------------------------
    # 환경 설정
    # ---------------------------------

    def update_environment(self, values):

        if not isinstance(values, dict):
            raise TypeError("환경 설정은 사전이어야 합니다.")

        updated = {}

        for key, value in values.items():

            if key not in self.state["environment"]:
                raise KeyError(f"지원하지 않는 환경 변수: {key}")

            if isinstance(value, bool):
                raise ValueError(f"{key} 값이 올바르지 않습니다.")

            try:
                value = float(value)
            except (TypeError, ValueError):
                raise ValueError(f"{key} 값은 숫자여야 합니다.")

            if value != value or value in (float("inf"), float("-inf")):
                raise ValueError(f"{key} 값은 유한한 숫자여야 합니다.")

            if key in ("temperature", "pressure") and value < 0:
                raise ValueError(f"{key} 값은 음수일 수 없습니다.")

            if key == "volume" and value <= 0:
                raise ValueError("부피는 0보다 커야 합니다.")

            if key == "concentration" and value < 0:
                raise ValueError("농도는 음수일 수 없습니다.")

            updated[key] = value

        self.state["environment"].update(updated)

        self._add_event(
            "environment_updated",
            updated
        )

        return copy.deepcopy(self.state["environment"])

    def get_environment(self):

        return copy.deepcopy(
            self.state["environment"]
        )

    # ---------------------------------
    # 화면 설정
    # ---------------------------------

    def update_settings(self, settings):

        if not isinstance(settings, dict):
            raise TypeError("설정은 사전이어야 합니다.")

        for key, value in settings.items():

            if key not in self.state["settings"]:
                raise KeyError(f"지원하지 않는 설정: {key}")

            if not isinstance(value, bool):
                raise ValueError(f"{key} 설정은 참 또는 거짓이어야 합니다.")

        self.state["settings"].update(settings)

        self._add_event(
            "settings_updated",
            settings
        )

        return copy.deepcopy(self.state["settings"])

    # ---------------------------------
    # 상태 조회
    # ---------------------------------

    def get_state(self):

        return copy.deepcopy(self.state)

    def get_status_summary(self):

        return {
            "active_lab": self.state["active_lab"],
            "simulation_status": self.state["simulation_status"],
            "simulation_speed": self.state["simulation_speed"],
            "simulation_time": self.state["simulation_time"],
            "selected_object": self.state["selected_object"],
            "selected_experiment": self.state["selected_experiment"]
        }

    # ---------------------------------
    # 이벤트 기록
    # ---------------------------------

    def get_events(self, limit=50):

        if isinstance(limit, bool) or not isinstance(limit, int):
            raise ValueError("limit은 정수여야 합니다.")

        if limit < 0:
            raise ValueError("limit은 음수일 수 없습니다.")

        return copy.deepcopy(
            self.state["events"][-limit:] if limit else []
        )

    # ---------------------------------
    # 상태 백업
    # ---------------------------------

    def export_state(self):

        return copy.deepcopy(self.state)

    def import_state(self, data):

        if not isinstance(data, dict):
            raise TypeError("상태 데이터가 잘못되었습니다.")

        required = [
            "active_lab",
            "simulation_status",
            "simulation_speed",
            "environment",
            "settings",
            "simulation_time"
        ]

        for key in required:

            if key not in data:
                raise ValueError(f"필수 상태가 없습니다: {key}")

        if data["active_lab"] not in self.VALID_LABS:
            raise ValueError("실험실 유형이 잘못되었습니다.")

        if data["simulation_status"] not in self.VALID_STATUSES:
            raise ValueError("시뮬레이션 상태가 잘못되었습니다.")

        if data["simulation_speed"] not in self.VALID_SPEEDS:
            raise ValueError("시뮬레이션 배속이 잘못되었습니다.")

        environment = data["environment"]

        if not isinstance(environment, dict):
            raise ValueError("환경 설정 데이터가 잘못되었습니다.")

        settings = data["settings"]

        if not isinstance(settings, dict):
            raise ValueError("화면 설정 데이터가 잘못되었습니다.")

        # 새 인스턴스에서 기본 구조와 값 검증
        candidate = LabStateEngine()

        candidate.update_environment(environment)
        candidate.update_settings(settings)

        simulation_time = candidate._number(
            data["simulation_time"],
            "simulation_time"
        )

        if simulation_time < 0:
            raise ValueError("시뮬레이션 시간은 음수일 수 없습니다.")

        new_state = copy.deepcopy(data)

        new_state["environment"] = candidate.get_environment()
        new_state["settings"] = candidate.state["settings"]
        new_state["simulation_time"] = simulation_time
        new_state.setdefault("selected_object", None)
        new_state.setdefault("selected_experiment", None)
        new_state.setdefault("events", [])
        new_state.setdefault("created_at", time.time())
        new_state["updated_at"] = time.time()

        if not isinstance(new_state["events"], list):
            raise ValueError("이벤트 기록은 리스트여야 합니다.")

        self.state = new_state

        self._add_event("state_imported")

        return True

    @staticmethod
    def _number(value, name):

        if isinstance(value, bool):
            raise ValueError(f"{name}은 숫자여야 합니다.")

        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"{name}은 숫자여야 합니다.")

        if not (
            value == value
            and value not in (float("inf"), float("-inf"))
        ):
            raise ValueError(f"{name}은 유효하지 않습니다.")

        return value


def create_lab_state_engine():

    return LabStateEngine()
