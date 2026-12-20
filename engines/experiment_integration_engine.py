
"""
MY CHEMISTRY LAB
Experiment Integration Engine

실험 시스템 통합 관리 엔진

기능:
- 실험 도구 통합
- 센서 통합
- 실험 장치 통합
- 실험 물질 배치 관리
- 실험 상태 관리
- 실험 단계 기록
- 전체 실험 현황 조회

주의:
이 파일은 기존 엔진을 연결하는 통합 계층이다.
각 엔진의 실제 물리 계산을 대신하지 않는다.
"""

from typing import Dict, List, Optional
import time
import uuid
import math


class ExperimentIntegrationEngine:

    def __init__(
        self,
        equipment_engine=None,
        sensor_engine=None,
        device_engine=None,
        material_database=None,
        experiment_manager=None
    ):
        self.equipment_engine = equipment_engine
        self.sensor_engine = sensor_engine
        self.device_engine = device_engine
        self.material_database = material_database
        self.experiment_manager = experiment_manager

        self.experiments: Dict[str, Dict] = {}
        self.active_experiment_id: Optional[str] = None

    @staticmethod
    def _finite(value, label):
        value = float(value)

        if not math.isfinite(value):
            raise ValueError(
                f"{label}은 유한한 숫자여야 합니다."
            )

        return value

    def _get_experiment(self, experiment_id):
        if experiment_id not in self.experiments:
            raise KeyError("실험을 찾을 수 없습니다.")

        return self.experiments[experiment_id]

    def create_experiment(
        self,
        name: str,
        description: str = ""
    ) -> Dict:
        """새 실험을 생성한다."""

        if not name or not name.strip():
            raise ValueError("실험 이름이 필요합니다.")

        experiment_id = str(uuid.uuid4())

        experiment = {
            "experiment_id": experiment_id,
            "name": name.strip(),
            "description": description,
            "status": "created",
            "created_at": time.time(),
            "updated_at": time.time(),
            "materials": [],
            "equipment_ids": [],
            "sensor_ids": [],
            "device_ids": [],
            "steps": [],
            "measurements": []
        }

        self.experiments[experiment_id] = experiment

        self._record_step(
            experiment_id,
            "실험 생성",
            {"description": description}
        )

        self.active_experiment_id = experiment_id

        return self.get_experiment(experiment_id)

    def _record_step(
        self,
        experiment_id: str,
        action: str,
        details=None
    ):
        experiment = self._get_experiment(experiment_id)

        event = {
            "event_id": str(uuid.uuid4()),
            "action": action,
            "timestamp": time.time(),
            "details": details or {}
        }

        experiment["steps"].append(event)
        experiment["updated_at"] = time.time()

    def set_active_experiment(
        self,
        experiment_id: str
    ) -> Dict:
        """현재 작업할 실험을 선택한다."""

        experiment = self._get_experiment(experiment_id)

        self.active_experiment_id = experiment_id

        return self.get_experiment(experiment_id)

    def add_material(
        self,
        experiment_id: str,
        material_name: str,
        amount: float,
        unit: str = "g"
    ) -> Dict:
        """실험에 사용할 물질을 등록한다."""

        experiment = self._get_experiment(experiment_id)

        if not material_name or not material_name.strip():
            raise ValueError("물질 이름이 필요합니다.")

        amount = self._finite(amount, "물질 양")

        if amount < 0:
            raise ValueError("물질 양은 0 이상이어야 합니다.")

        if not unit:
            raise ValueError("단위가 필요합니다.")

        material = {
            "name": material_name.strip(),
            "amount": amount,
            "unit": unit,
            "added_at": time.time()
        }

        experiment["materials"].append(material)

        self._record_step(
            experiment_id,
            "물질 등록",
            material
        )

        return self.get_experiment(experiment_id)

    def attach_equipment(
        self,
        experiment_id: str,
        equipment_id: str
    ) -> Dict:
        """실험에 도구를 연결한다."""

        experiment = self._get_experiment(experiment_id)

        if self.equipment_engine is None:
            raise RuntimeError("실험 도구 엔진이 연결되지 않았습니다.")

        self.equipment_engine.get_equipment(equipment_id)

        if equipment_id not in experiment["equipment_ids"]:
            experiment["equipment_ids"].append(equipment_id)

        self._record_step(
            experiment_id,
            "실험 도구 연결",
            {"equipment_id": equipment_id}
        )

        return self.get_experiment(experiment_id)

    def attach_sensor(
        self,
        experiment_id: str,
        sensor_id: str
    ) -> Dict:
        """실험에 센서를 연결한다."""

        experiment = self._get_experiment(experiment_id)

        if self.sensor_engine is None:
            raise RuntimeError("센서 엔진이 연결되지 않았습니다.")

        self.sensor_engine._get_sensor(sensor_id)

        if sensor_id not in experiment["sensor_ids"]:
            experiment["sensor_ids"].append(sensor_id)

        self._record_step(
            experiment_id,
            "센서 연결",
            {"sensor_id": sensor_id}
        )

        return self.get_experiment(experiment_id)

    def attach_device(
        self,
        experiment_id: str,
        device_id: str
    ) -> Dict:
        """실험에 장치를 연결한다."""

        experiment = self._get_experiment(experiment_id)

        if self.device_engine is None:
            raise RuntimeError("실험 장치 엔진이 연결되지 않았습니다.")

        self.device_engine.get_device(device_id)

        if device_id not in experiment["device_ids"]:
            experiment["device_ids"].append(device_id)

        self._record_step(
            experiment_id,
            "실험 장치 연결",
            {"device_id": device_id}
        )

        return self.get_experiment(experiment_id)

    def start_experiment(
        self,
        experiment_id: str
    ) -> Dict:
        """실험을 시작한다."""

        experiment = self._get_experiment(experiment_id)

        if experiment["status"] == "running":
            raise ValueError("이미 실행 중인 실험입니다.")

        if experiment["status"] == "completed":
            raise ValueError("완료된 실험은 다시 시작할 수 없습니다.")

        experiment["status"] = "running"

        self._record_step(
            experiment_id,
            "실험 시작"
        )

        return self.get_experiment(experiment_id)

    def pause_experiment(
        self,
        experiment_id: str
    ) -> Dict:
        """실험을 일시 정지한다."""

        experiment = self._get_experiment(experiment_id)

        if experiment["status"] != "running":
            raise ValueError("실행 중인 실험이 아닙니다.")

        experiment["status"] = "paused"

        self._record_step(
            experiment_id,
            "실험 일시 정지"
        )

        return self.get_experiment(experiment_id)

    def resume_experiment(
        self,
        experiment_id: str
    ) -> Dict:
        """일시 정지한 실험을 재개한다."""

        experiment = self._get_experiment(experiment_id)

        if experiment["status"] != "paused":
            raise ValueError("일시 정지 상태가 아닙니다.")

        experiment["status"] = "running"

        self._record_step(
            experiment_id,
            "실험 재개"
        )

        return self.get_experiment(experiment_id)

    def complete_experiment(
        self,
        experiment_id: str
    ) -> Dict:
        """실험을 완료 상태로 변경한다."""

        experiment = self._get_experiment(experiment_id)

        if experiment["status"] not in ("running", "paused"):
            raise ValueError("실행 중이거나 일시 정지된 실험만 완료할 수 있습니다.")

        experiment["status"] = "completed"

        self._record_step(
            experiment_id,
            "실험 완료"
        )

        return self.get_experiment(experiment_id)

    def record_measurement(
        self,
        experiment_id: str,
        sensor_id: str,
        actual_value: float
    ) -> Dict:
        """연결된 센서로 측정하고 실험에 기록한다."""

        experiment = self._get_experiment(experiment_id)

        if experiment["status"] != "running":
            raise ValueError("실행 중인 실험에서만 측정할 수 있습니다.")

        if sensor_id not in experiment["sensor_ids"]:
            raise ValueError("이 실험에 연결되지 않은 센서입니다.")

        if self.sensor_engine is None:
            raise RuntimeError("센서 엔진이 연결되지 않았습니다.")

        measurement = self.sensor_engine.measure(
            sensor_id,
            actual_value
        )

        experiment["measurements"].append(
            measurement.copy()
        )

        self._record_step(
            experiment_id,
            "측정 기록",
            {
                "measurement_id": measurement["measurement_id"],
                "value": measurement["measured_value"],
                "unit": measurement["unit"]
            }
        )

        return measurement

    def get_experiment(
        self,
        experiment_id: str
    ) -> Dict:
        """실험 정보를 복사해 반환한다."""

        experiment = self._get_experiment(experiment_id)

        result = {}

        for key, value in experiment.items():
            if isinstance(value, list):
                result[key] = [
                    item.copy() if isinstance(item, dict) else item
                    for item in value
                ]
            else:
                result[key] = value

        return result

    def get_all_experiments(self) -> List[Dict]:
        """모든 실험 목록을 반환한다."""

        return [
            self.get_experiment(experiment_id)
            for experiment_id in self.experiments
        ]

    def get_active_experiment(self) -> Optional[Dict]:
        """현재 선택된 실험을 반환한다."""

        if self.active_experiment_id is None:
            return None

        return self.get_experiment(
            self.active_experiment_id
        )

    def get_summary(self) -> Dict:
        """전체 실험 시스템의 현황."""

        experiments = list(self.experiments.values())

        return {
            "experiment_count": len(experiments),
            "created_count": sum(
                1 for item in experiments
                if item["status"] == "created"
            ),
            "running_count": sum(
                1 for item in experiments
                if item["status"] == "running"
            ),
            "paused_count": sum(
                1 for item in experiments
                if item["status"] == "paused"
            ),
            "completed_count": sum(
                1 for item in experiments
                if item["status"] == "completed"
            ),
            "active_experiment_id": self.active_experiment_id
        }

    def delete_experiment(
        self,
        experiment_id: str
    ) -> bool:
        """실험 기록을 제거한다."""

        self._get_experiment(experiment_id)

        del self.experiments[experiment_id]

        if self.active_experiment_id == experiment_id:
            self.active_experiment_id = None

        return True

    def clear(self):
        """모든 통합 실험 데이터를 초기화한다."""

        self.experiments.clear()
        self.active_experiment_id = None


def create_experiment_integration_engine(**kwargs):
    return ExperimentIntegrationEngine(**kwargs)
