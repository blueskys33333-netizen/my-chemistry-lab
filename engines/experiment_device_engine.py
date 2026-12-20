
"""
MY CHEMISTRY LAB
Experiment Device Engine

실험 장치 관리 엔진

기능:
- 가열 장치
- 냉각 장치
- 교반 장치
- 광원 장치
- 전기장 발생 장치
- 장치 작동 및 정지
- 출력 세기 관리
- 장치 상태 기록

주의:
실제 하드웨어를 작동시키지 않는 교육용 시뮬레이션이다.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
import math
import time
import uuid


@dataclass
class ExperimentDevice:
    device_id: str
    name: str
    device_type: str
    power: float = 0.0
    target_value: Optional[float] = None
    is_running: bool = False
    is_available: bool = True
    elapsed_seconds: float = 0.0
    created_at: float = 0.0

    def to_dict(self) -> Dict:
        return {
            "device_id": self.device_id,
            "name": self.name,
            "device_type": self.device_type,
            "power": self.power,
            "target_value": self.target_value,
            "is_running": self.is_running,
            "is_available": self.is_available,
            "elapsed_seconds": self.elapsed_seconds,
            "created_at": self.created_at
        }


class ExperimentDeviceEngine:
    """가상 실험 장치의 상태와 출력을 관리한다."""

    DEVICE_TYPES = {
        "heater": {
            "name": "가열 장치",
            "unit": "W",
            "max_power": 1000.0
        },
        "cooler": {
            "name": "냉각 장치",
            "unit": "W",
            "max_power": 1000.0
        },
        "stirrer": {
            "name": "교반 장치",
            "unit": "rpm",
            "max_power": 1500.0
        },
        "light": {
            "name": "광원 장치",
            "unit": "%",
            "max_power": 100.0
        },
        "electric_field": {
            "name": "전기장 발생 장치",
            "unit": "V/m",
            "max_power": 100000.0
        },
        "magnetic_field": {
            "name": "자기장 발생 장치",
            "unit": "T",
            "max_power": 10.0
        }
    }

    def __init__(self):
        self.devices: Dict[str, ExperimentDevice] = {}
        self.history: List[Dict] = []

    @staticmethod
    def _finite(value, label):
        value = float(value)

        if not math.isfinite(value):
            raise ValueError(
                f"{label}은 유한한 숫자여야 합니다."
            )

        return value

    @staticmethod
    def _non_negative(value, label):
        value = float(value)

        if not math.isfinite(value) or value < 0:
            raise ValueError(
                f"{label}은 0 이상의 값이어야 합니다."
            )

        return value

    def _get_device(self, device_id: str) -> ExperimentDevice:
        if device_id not in self.devices:
            raise KeyError("실험 장치를 찾을 수 없습니다.")

        return self.devices[device_id]

    def _record(self, action: str, device_id: str, details=None):
        self.history.append({
            "action": action,
            "device_id": device_id,
            "timestamp": time.time(),
            "details": details or {}
        })

    def create_device(
        self,
        device_type: str,
        name: Optional[str] = None
    ) -> ExperimentDevice:
        """새 실험 장치를 생성한다."""

        if device_type not in self.DEVICE_TYPES:
            raise ValueError(
                f"지원하지 않는 장치입니다: {device_type}"
            )

        info = self.DEVICE_TYPES[device_type]

        device = ExperimentDevice(
            device_id=str(uuid.uuid4()),
            name=name or info["name"],
            device_type=device_type,
            created_at=time.time()
        )

        self.devices[device.device_id] = device

        self._record(
            "create",
            device.device_id,
            {"device_type": device_type}
        )

        return device

    def set_power(
        self,
        device_id: str,
        power: float
    ) -> Dict:
        """장치의 출력 세기를 설정한다."""

        device = self._get_device(device_id)

        value = self._non_negative(
            power, "출력"
        )

        maximum = self.DEVICE_TYPES[
            device.device_type
        ]["max_power"]

        if value > maximum:
            raise ValueError(
                f"출력은 최대 {maximum}까지 설정할 수 있습니다."
            )

        if not device.is_available:
            raise ValueError("사용할 수 없는 장치입니다.")

        device.power = value

        self._record(
            "set_power",
            device_id,
            {"power": value}
        )

        return device.to_dict()

    def set_target(
        self,
        device_id: str,
        target_value: float
    ) -> Dict:
        """장치의 목표값을 설정한다."""

        device = self._get_device(device_id)

        target = self._finite(
            target_value, "목표값"
        )

        if device.device_type == "heater" and target < 0:
            raise ValueError("목표 온도는 0°C 이상이어야 합니다.")

        if device.device_type == "cooler" and target < -273.15:
            raise ValueError("절대영도보다 낮은 온도는 불가능합니다.")

        device.target_value = target

        self._record(
            "set_target",
            device_id,
            {"target_value": target}
        )

        return device.to_dict()

    def start_device(self, device_id: str) -> Dict:
        """장치를 작동시킨다."""

        device = self._get_device(device_id)

        if not device.is_available:
            raise ValueError("사용할 수 없는 장치입니다.")

        if device.power <= 0:
            raise ValueError("먼저 출력 세기를 설정해야 합니다.")

        if device.is_running:
            return device.to_dict()

        device.is_running = True

        self._record(
            "start",
            device_id
        )

        return device.to_dict()

    def stop_device(self, device_id: str) -> Dict:
        """장치를 정지시킨다."""

        device = self._get_device(device_id)

        device.is_running = False

        self._record(
            "stop",
            device_id
        )

        return device.to_dict()

    def advance_time(
        self,
        device_id: str,
        delta_seconds: float
    ) -> Dict:
        """
        시뮬레이션 시간을 진행한다.

        실제 온도나 물리량을 자동 변경하지 않고
        장치의 작동 시간을 기록한다.
        """

        device = self._get_device(device_id)

        delta = self._non_negative(
            delta_seconds, "시간 간격"
        )

        if device.is_running:
            device.elapsed_seconds += delta

        self._record(
            "advance_time",
            device_id,
            {"delta_seconds": delta}
        )

        return device.to_dict()

    def set_available(
        self,
        device_id: str,
        available: bool
    ) -> Dict:
        """장치 사용 가능 여부를 변경한다."""

        device = self._get_device(device_id)

        device.is_available = bool(available)

        if not device.is_available:
            device.is_running = False

        self._record(
            "availability_change",
            device_id,
            {"available": device.is_available}
        )

        return device.to_dict()

    def remove_device(self, device_id: str) -> bool:
        """장치를 제거한다."""

        self._get_device(device_id)

        del self.devices[device_id]

        self._record(
            "remove",
            device_id
        )

        return True

    def get_device(self, device_id: str) -> Dict:
        """장치 하나의 정보를 반환한다."""

        return self._get_device(device_id).to_dict()

    def get_all_devices(self) -> List[Dict]:
        """전체 장치 목록을 반환한다."""

        return [
            device.to_dict()
            for device in self.devices.values()
        ]

    def get_running_devices(self) -> List[Dict]:
        """현재 작동 중인 장치를 반환한다."""

        return [
            device.to_dict()
            for device in self.devices.values()
            if device.is_running
        ]

    def get_history(self) -> List[Dict]:
        """장치 작동 기록을 반환한다."""

        return [
            record.copy()
            for record in self.history
        ]

    def get_summary(self) -> Dict:
        """장치 시스템 요약."""

        return {
            "device_count": len(self.devices),
            "running_count": sum(
                1 for device in self.devices.values()
                if device.is_running
            ),
            "available_count": sum(
                1 for device in self.devices.values()
                if device.is_available
            ),
            "total_elapsed_seconds": sum(
                device.elapsed_seconds
                for device in self.devices.values()
            )
        }

    def clear(self):
        """장치와 기록을 초기화한다."""

        self.devices.clear()
        self.history.clear()


def create_experiment_device_engine():
    return ExperimentDeviceEngine()
