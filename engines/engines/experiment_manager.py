
"""
MY CHEMISTRY LAB
Experiment Manager

실험 상태 및 기록 관리
- 실험 생성
- 실험 저장
- 실험 불러오기
- 실험 초기화
- 실험 기록
- 물질 배치 정보 관리
- 환경 변수 관리
- 실험 데이터 비교

저장 형식: JSON
"""

import json
import os
import copy
from datetime import datetime
from typing import Dict, List, Optional


class ExperimentManager:

    def __init__(self, storage_dir="experiments"):
        self.storage_dir = storage_dir
        self.current_experiment = None
        self.experiment_history: List[dict] = []

        os.makedirs(self.storage_dir, exist_ok=True)

    # ---------------------------------
    # 기본 실험 데이터
    # ---------------------------------

    def create_default_experiment(
        self,
        name="새로운 실험",
        lab_type="Macro Lab"
    ):

        return {
            "name": name,
            "lab_type": lab_type,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),

            "simulation": {
                "running": False,
                "time": 0.0,
                "time_speed": 1.0,
                "paused": False
            },

            "environment": {
                "temperature": 25.0,
                "pressure": 101325.0,
                "energy": 0.0,
                "electric_field": 0.0,
                "volume": 1.0,
                "stirring_speed": 0.0,
                "light_intensity": 0.0
            },

            "materials": [],

            "equipment": [],

            "measurements": [],

            "graphs": [],

            "notes": [],

            "events": []
        }

    # ---------------------------------
    # 실험 생성 및 선택
    # ---------------------------------

    def new_experiment(
        self,
        name="새로운 실험",
        lab_type="Macro Lab"
    ):

        if lab_type not in ["Micro Lab", "Macro Lab"]:
            raise ValueError("지원하지 않는 실험실 유형입니다.")

        self.current_experiment = (
            self.create_default_experiment(
                name=name,
                lab_type=lab_type
            )
        )

        self.add_event("실험 생성")

        return self.get_current_experiment()

    def get_current_experiment(self):

        if self.current_experiment is None:
            return None

        return copy.deepcopy(self.current_experiment)

    def require_experiment(self):

        if self.current_experiment is None:
            raise RuntimeError("먼저 실험을 생성해야 합니다.")

    # ---------------------------------
    # 환경 변수 변경
    # ---------------------------------

    def update_environment(self, **kwargs):

        self.require_experiment()

        allowed = {
            "temperature",
            "pressure",
            "energy",
            "electric_field",
            "volume",
            "stirring_speed",
            "light_intensity"
        }

        for key, value in kwargs.items():

            if key not in allowed:
                raise ValueError(
                    f"지원하지 않는 환경 변수입니다: {key}"
                )

            self.current_experiment[
                "environment"
            ][key] = value

        self._update_timestamp()
        self.add_event("환경 변수 변경")

        return copy.deepcopy(
            self.current_experiment["environment"]
        )

    # ---------------------------------
    # 물질 배치
    # ---------------------------------

    def add_material(
        self,
        material_name,
        x=0.0,
        y=0.0,
        amount=1.0,
        unit="mol",
        material_type="substance",
        properties=None
    ):

        self.require_experiment()

        material = {
            "id": len(self.current_experiment["materials"]) + 1,
            "name": material_name,
            "x": float(x),
            "y": float(y),
            "amount": float(amount),
            "unit": unit,
            "type": material_type,
            "properties": properties or {}
        }

        self.current_experiment["materials"].append(material)

        self._update_timestamp()
        self.add_event(f"물질 배치: {material_name}")

        return copy.deepcopy(material)

    def remove_material(self, material_id):

        self.require_experiment()

        materials = self.current_experiment["materials"]

        before = len(materials)

        self.current_experiment["materials"] = [
            material
            for material in materials
            if material["id"] != material_id
        ]

        removed = len(self.current_experiment["materials"]) < before

        if removed:
            self._update_timestamp()
            self.add_event(f"물질 제거: {material_id}")

        return removed

    def move_material(self, material_id, x, y):

        self.require_experiment()

        for material in self.current_experiment["materials"]:

            if material["id"] == material_id:
                material["x"] = float(x)
                material["y"] = float(y)

                self._update_timestamp()
                self.add_event(
                    f"물질 이동: {material['name']}"
                )

                return True

        return False

    # ---------------------------------
    # 실험 도구 관리
    # ---------------------------------

    def add_equipment(
        self,
        equipment_name,
        x=0.0,
        y=0.0,
        properties=None
    ):

        self.require_experiment()

        equipment = {
            "id": len(self.current_experiment["equipment"]) + 1,
            "name": equipment_name,
            "x": float(x),
            "y": float(y),
            "properties": properties or {}
        }

        self.current_experiment["equipment"].append(equipment)

        self._update_timestamp()
        self.add_event(f"도구 추가: {equipment_name}")

        return copy.deepcopy(equipment)

    def remove_equipment(self, equipment_id):

        self.require_experiment()

        equipment = self.current_experiment["equipment"]

        before = len(equipment)

        self.current_experiment["equipment"] = [
            item for item in equipment
            if item["id"] != equipment_id
        ]

        removed = len(
            self.current_experiment["equipment"]
        ) < before

        if removed:
            self._update_timestamp()
            self.add_event(f"도구 제거: {equipment_id}")

        return removed

    # ---------------------------------
    # 시뮬레이션 시간 관리
    # ---------------------------------

    def set_time_speed(self, speed):

        self.require_experiment()

        allowed = [0.25, 1.0, 2.0, 5.0, 10.0]

        if speed not in allowed:
            raise ValueError("지원하지 않는 시간 배속입니다.")

        self.current_experiment[
            "simulation"
        ]["time_speed"] = speed

        self._update_timestamp()

        return speed

    def advance_time(self, elapsed_seconds):

        self.require_experiment()

        if elapsed_seconds < 0:
            raise ValueError("시간은 음수일 수 없습니다.")

        simulation = self.current_experiment["simulation"]

        if simulation["running"] and not simulation["paused"]:

            simulation["time"] += (
                elapsed_seconds * simulation["time_speed"]
            )

        self._update_timestamp()

        return simulation["time"]

    def start_simulation(self):

        self.require_experiment()

        simulation = self.current_experiment["simulation"]

        simulation["running"] = True
        simulation["paused"] = False

        self.add_event("시뮬레이션 시작")

    def pause_simulation(self):

        self.require_experiment()

        simulation = self.current_experiment["simulation"]

        simulation["paused"] = True

        self.add_event("시뮬레이션 일시정지")

    def stop_simulation(self):

        self.require_experiment()

        simulation = self.current_experiment["simulation"]

        simulation["running"] = False
        simulation["paused"] = False

        self.add_event("시뮬레이션 정지")

    # ---------------------------------
    # 측정 기록
    # ---------------------------------

    def add_measurement(self, measurement):

        self.require_experiment()

        self.current_experiment[
            "measurements"
        ].append(copy.deepcopy(measurement))

        self._update_timestamp()

    # ---------------------------------
    # 그래프 데이터
    # ---------------------------------

    def add_graph(self, graph_data):

        self.require_experiment()

        self.current_experiment[
            "graphs"
        ].append(copy.deepcopy(graph_data))

        self._update_timestamp()

    # ---------------------------------
    # 실험 노트
    # ---------------------------------

    def add_note(self, content):

        self.require_experiment()

        note = {
            "content": str(content),
            "created_at": datetime.now().isoformat()
        }

        self.current_experiment["notes"].append(note)

        self._update_timestamp()

        return copy.deepcopy(note)

    # ---------------------------------
    # 이벤트 기록
    # ---------------------------------

    def add_event(self, description):

        if self.current_experiment is None:
            return

        event = {
            "description": description,
            "time": self.current_experiment[
                "simulation"
            ]["time"],
            "timestamp": datetime.now().isoformat()
        }

        self.current_experiment["events"].append(event)

    def get_events(self):

        self.require_experiment()

        return copy.deepcopy(
            self.current_experiment["events"]
        )

    # ---------------------------------
    # JSON 저장
    # ---------------------------------

    def save_experiment(self, filename=None):

        self.require_experiment()

        if filename is None:
            filename = (
                self.current_experiment["name"]
                .replace(" ", "_")
                + ".json"
            )

        if not filename.endswith(".json"):
            filename += ".json"

        # 경로 조작 방지: 파일 이름만 허용
        filename = os.path.basename(filename)

        path = os.path.join(
            self.storage_dir,
            filename
        )

        self.current_experiment["updated_at"] = (
            datetime.now().isoformat()
        )

        with open(path, "w", encoding="utf-8") as file:
            json.dump(
                self.current_experiment,
                file,
                ensure_ascii=False,
                indent=4
            )

        return path

    # ---------------------------------
    # JSON 불러오기
    # ---------------------------------

    def load_experiment(self, filename):

        filename = os.path.basename(filename)

        if not filename.endswith(".json"):
            filename += ".json"

        path = os.path.join(
            self.storage_dir,
            filename
        )

        if not os.path.exists(path):
            raise FileNotFoundError(
                f"실험 파일을 찾을 수 없습니다: {filename}"
            )

        with open(path, "r", encoding="utf-8") as file:
            loaded = json.load(file)

        required = {
            "name",
            "lab_type",
            "simulation",
            "environment",
            "materials",
            "equipment"
        }

        if not required.issubset(loaded.keys()):
            raise ValueError("올바르지 않은 실험 파일입니다.")

        if loaded["lab_type"] not in ["Micro Lab", "Macro Lab"]:
            raise ValueError("지원하지 않는 실험실 유형입니다.")

        self.current_experiment = loaded

        self.add_event("저장된 실험 불러오기")

        return self.get_current_experiment()

    # ---------------------------------
    # 실험 초기화
    # ---------------------------------

    def reset_experiment(self):

        self.require_experiment()

        name = self.current_experiment["name"]
        lab_type = self.current_experiment["lab_type"]

        self.current_experiment = (
            self.create_default_experiment(
                name=name,
                lab_type=lab_type
            )
        )

        self.add_event("실험 초기화")

        return self.get_current_experiment()

    # ---------------------------------
    # 현재 실험 기록 보관
    # ---------------------------------

    def archive_current_experiment(self):

        self.require_experiment()

        self.experiment_history.append(
            self.get_current_experiment()
        )

        return len(self.experiment_history)

    def get_archived_experiments(self):

        return copy.deepcopy(self.experiment_history)

    # ---------------------------------
    # 실험 비교
    # ---------------------------------

    def compare_experiments(self, experiment_a, experiment_b):

        keys = [
            "temperature",
            "pressure",
            "volume",
            "energy"
        ]

        comparison = {}

        env_a = experiment_a.get("environment", {})
        env_b = experiment_b.get("environment", {})

        for key in keys:

            value_a = env_a.get(key)
            value_b = env_b.get(key)

            comparison[key] = {
                "experiment_a": value_a,
                "experiment_b": value_b,
                "difference": (
                    value_b - value_a
                    if value_a is not None and value_b is not None
                    else None
                )
            }

        return comparison

    # ---------------------------------
    # 내부 업데이트
    # ---------------------------------

    def _update_timestamp(self):

        if self.current_experiment is not None:

            self.current_experiment["updated_at"] = (
                datetime.now().isoformat()
            )


# ---------------------------------
# 기본 관리자 생성
# ---------------------------------

def create_experiment_manager(storage_dir="experiments"):
    return ExperimentManager(storage_dir)
