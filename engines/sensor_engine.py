
"""
MY CHEMISTRY LAB
Sensor Engine

실험실 센서 관리 엔진

기능:
- 온도 센서
- 압력 센서
- pH 센서
- 질량 센서
- 부피 센서
- 농도 센서
- 센서 측정 기록
- 측정값 통계
- 센서 보정
- 센서 상태 관리

주의:
실제 하드웨어 센서가 아닌 시뮬레이션용 센서 모델이다.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
import math
import time
import uuid
import statistics


@dataclass
class Sensor:
    sensor_id: str
    name: str
    sensor_type: str
    unit: str
    minimum: float
    maximum: float
    precision: int = 3
    offset: float = 0.0
    scale: float = 1.0
    is_active: bool = True
    measurements: List[Dict] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return {
            "sensor_id": self.sensor_id,
            "name": self.name,
            "sensor_type": self.sensor_type,
            "unit": self.unit,
            "minimum": self.minimum,
            "maximum": self.maximum,
            "precision": self.precision,
            "offset": self.offset,
            "scale": self.scale,
            "is_active": self.is_active,
            "measurement_count": len(self.measurements)
        }


class SensorEngine:
    """가상 실험 센서의 생성과 측정을 관리한다."""

    SENSOR_TYPES = {
        "temperature": {
            "name": "온도 센서",
            "unit": "°C",
            "minimum": -273.15,
            "maximum": 100000.0
        },
        "pressure": {
            "name": "압력 센서",
            "unit": "Pa",
            "minimum": 0.0,
            "maximum": 1e12
        },
        "ph": {
            "name": "pH 센서",
            "unit": "pH",
            "minimum": 0.0,
            "maximum": 14.0
        },
        "mass": {
            "name": "질량 센서",
            "unit": "g",
            "minimum": 0.0,
            "maximum": 1e9
        },
        "volume": {
            "name": "부피 센서",
            "unit": "mL",
            "minimum": 0.0,
            "maximum": 1e9
        },
        "concentration": {
            "name": "농도 센서",
            "unit": "mol/L",
            "minimum": 0.0,
            "maximum": 1e6
        },
        "density": {
            "name": "밀도 센서",
            "unit": "kg/m³",
            "minimum": 0.0,
            "maximum": 1e9
        },
        "conductivity": {
            "name": "전기 전도도 센서",
            "unit": "S/m",
            "minimum": 0.0,
            "maximum": 1e9
        }
    }

    def __init__(self):
        self.sensors: Dict[str, Sensor] = {}
        self.global_history: List[Dict] = []

    @staticmethod
    def _finite(value, label):
        value = float(value)

        if not math.isfinite(value):
            raise ValueError(
                f"{label}은 유한한 숫자여야 합니다."
            )

        return value

    @staticmethod
    def _positive(value, label):
        value = float(value)

        if not math.isfinite(value) or value <= 0:
            raise ValueError(
                f"{label}은 0보다 커야 합니다."
            )

        return value

    def _get_sensor(self, sensor_id: str) -> Sensor:
        if sensor_id not in self.sensors:
            raise KeyError("센서를 찾을 수 없습니다.")

        return self.sensors[sensor_id]

    def create_sensor(
        self,
        sensor_type: str,
        name: Optional[str] = None,
        precision: int = 3
    ) -> Sensor:
        """지원되는 종류의 센서를 생성한다."""

        if sensor_type not in self.SENSOR_TYPES:
            raise ValueError(
                f"지원하지 않는 센서입니다: {sensor_type}"
            )

        if (
            isinstance(precision, bool)
            or not isinstance(precision, int)
            or not 0 <= precision <= 12
        ):
            raise ValueError(
                "정밀도는 0~12 사이의 정수여야 합니다."
            )

        info = self.SENSOR_TYPES[sensor_type]

        sensor_id = str(uuid.uuid4())

        sensor = Sensor(
            sensor_id=sensor_id,
            name=name or info["name"],
            sensor_type=sensor_type,
            unit=info["unit"],
            minimum=info["minimum"],
            maximum=info["maximum"],
            precision=precision
        )

        self.sensors[sensor_id] = sensor

        return sensor

    def measure(
        self,
        sensor_id: str,
        actual_value: float,
        timestamp: Optional[float] = None
    ) -> Dict:
        """
        센서의 측정값을 생성한다.

        보정식:
        measured = actual * scale + offset
        """

        sensor = self._get_sensor(sensor_id)

        if not sensor.is_active:
            raise ValueError("비활성화된 센서입니다.")

        actual = self._finite(
            actual_value, "실제 입력값"
        )

        if not sensor.minimum <= actual <= sensor.maximum:
            raise ValueError(
                f"입력값은 {sensor.minimum}~{sensor.maximum} "
                f"{sensor.unit} 범위여야 합니다."
            )

        measured = (
            actual * sensor.scale + sensor.offset
        )

        measured = round(
            measured,
            sensor.precision
        )

        record = {
            "measurement_id": str(uuid.uuid4()),
            "sensor_id": sensor.sensor_id,
            "sensor_name": sensor.name,
            "sensor_type": sensor.sensor_type,
            "actual_value": actual,
            "measured_value": measured,
            "unit": sensor.unit,
            "timestamp": (
                time.time()
                if timestamp is None
                else self._finite(timestamp, "시간")
            )
        }

        sensor.measurements.append(record)
        self.global_history.append(record.copy())

        return record

    def calibrate_sensor(
        self,
        sensor_id: str,
        reference_value: float,
        measured_reference: float
    ) -> Dict:
        """
        기준값을 이용해 센서를 보정한다.

        단일 기준점 보정:
        offset = reference - measured
        scale은 1로 설정한다.
        """

        sensor = self._get_sensor(sensor_id)

        reference = self._finite(
            reference_value, "기준값"
        )

        measured = self._finite(
            measured_reference, "현재 측정값"
        )

        if not sensor.minimum <= reference <= sensor.maximum:
            raise ValueError("기준값이 센서 범위를 벗어났습니다.")

        sensor.scale = 1.0
        sensor.offset = reference - measured

        result = {
            "sensor_id": sensor_id,
            "reference_value": reference,
            "measured_reference": measured,
            "new_offset": sensor.offset,
            "new_scale": sensor.scale
        }

        return result

    def set_calibration(
        self,
        sensor_id: str,
        scale: float,
        offset: float
    ) -> Dict:
        """센서의 배율과 오프셋을 직접 설정한다."""

        sensor = self._get_sensor(sensor_id)

        scale = self._positive(scale, "배율")
        offset = self._finite(offset, "오프셋")

        sensor.scale = scale
        sensor.offset = offset

        return {
            "sensor_id": sensor_id,
            "scale": scale,
            "offset": offset
        }

    def activate_sensor(
        self,
        sensor_id: str,
        active: bool = True
    ) -> Dict:
        """센서를 활성화하거나 비활성화한다."""

        sensor = self._get_sensor(sensor_id)
        sensor.is_active = bool(active)

        return sensor.to_dict()

    def get_measurements(
        self,
        sensor_id: str
    ) -> List[Dict]:
        """특정 센서의 측정 기록을 반환한다."""

        sensor = self._get_sensor(sensor_id)

        return [
            record.copy()
            for record in sensor.measurements
        ]

    def get_global_history(self) -> List[Dict]:
        """모든 센서의 측정 기록을 반환한다."""

        return [
            record.copy()
            for record in self.global_history
        ]

    def calculate_statistics(
        self,
        sensor_id: str
    ) -> Dict:
        """센서 측정값의 통계를 계산한다."""

        sensor = self._get_sensor(sensor_id)

        values = [
            record["measured_value"]
            for record in sensor.measurements
        ]

        if not values:
            return {
                "count": 0,
                "message": "측정 데이터가 없습니다."
            }

        return {
            "count": len(values),
            "mean": statistics.mean(values),
            "median": statistics.median(values),
            "minimum": min(values),
            "maximum": max(values),
            "standard_deviation": (
                statistics.stdev(values)
                if len(values) >= 2
                else 0.0
            ),
            "unit": sensor.unit
        }

    def clear_measurements(
        self,
        sensor_id: str
    ) -> Dict:
        """특정 센서의 측정 기록을 삭제한다."""

        sensor = self._get_sensor(sensor_id)

        sensor.measurements.clear()

        self.global_history = [
            record
            for record in self.global_history
            if record["sensor_id"] != sensor_id
        ]

        return {
            "sensor_id": sensor_id,
            "cleared": True
        }

    def remove_sensor(
        self,
        sensor_id: str
    ) -> bool:
        """센서를 제거한다."""

        self._get_sensor(sensor_id)

        del self.sensors[sensor_id]

        self.global_history = [
            record
            for record in self.global_history
            if record["sensor_id"] != sensor_id
        ]

        return True

    def get_all_sensors(self) -> List[Dict]:
        """모든 센서 정보를 반환한다."""

        return [
            sensor.to_dict()
            for sensor in self.sensors.values()
        ]

    def get_summary(self) -> Dict:
        """센서 시스템 전체 요약."""

        return {
            "sensor_count": len(self.sensors),
            "active_sensor_count": sum(
                1 for sensor in self.sensors.values()
                if sensor.is_active
            ),
            "measurement_count": len(self.global_history),
            "sensor_types": list(
                set(
                    sensor.sensor_type
                    for sensor in self.sensors.values()
                )
            )
        }

    def clear(self):
        """모든 센서와 기록을 초기화한다."""

        self.sensors.clear()
        self.global_history.clear()


def create_sensor_engine():
    return SensorEngine()
