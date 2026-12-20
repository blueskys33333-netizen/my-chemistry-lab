
"""
MY CHEMISTRY LAB
Lab Equipment Engine

실험 도구 관리 엔진

기능:
- 실험 도구 등록
- 도구 배치 및 이동
- 도구별 용량 관리
- 도구 내부 물질 관리
- 물질 넣기 및 꺼내기
- 도구 상태 확인
- 도구 목록 및 실험 기록
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
import uuid
import math


@dataclass
class LabEquipment:
    equipment_id: str
    name: str
    category: str
    capacity_ml: float
    x: float = 0.0
    y: float = 0.0
    contents: Dict[str, float] = field(default_factory=dict)
    temperature_c: float = 25.0
    is_clean: bool = True
    is_broken: bool = False

    @property
    def total_volume_ml(self) -> float:
        return sum(self.contents.values())

    @property
    def remaining_capacity_ml(self) -> float:
        return max(
            0.0,
            self.capacity_ml - self.total_volume_ml
        )

    def to_dict(self) -> Dict:
        return {
            "equipment_id": self.equipment_id,
            "name": self.name,
            "category": self.category,
            "capacity_ml": self.capacity_ml,
            "x": self.x,
            "y": self.y,
            "contents": dict(self.contents),
            "total_volume_ml": self.total_volume_ml,
            "remaining_capacity_ml": self.remaining_capacity_ml,
            "temperature_c": self.temperature_c,
            "is_clean": self.is_clean,
            "is_broken": self.is_broken
        }


class LabEquipmentEngine:
    """실험 도구의 생성과 상태를 관리한다."""

    EQUIPMENT_TYPES = {
        "beaker": {
            "name": "비커",
            "category": "용기"
        },
        "flask": {
            "name": "삼각 플라스크",
            "category": "용기"
        },
        "test_tube": {
            "name": "시험관",
            "category": "용기"
        },
        "measuring_cylinder": {
            "name": "메스실린더",
            "category": "측정 도구"
        },
        "dropper": {
            "name": "스포이드",
            "category": "이동 도구"
        },
        "thermometer": {
            "name": "온도계",
            "category": "측정 도구"
        },
        "balance": {
            "name": "전자저울",
            "category": "측정 도구"
        },
        "stirrer": {
            "name": "교반기",
            "category": "실험 장치"
        },
        "ph_meter": {
            "name": "pH 측정기",
            "category": "측정 도구"
        },
        "pressure_gauge": {
            "name": "압력계",
            "category": "측정 도구"
        },
        "burette": {
            "name": "뷰렛",
            "category": "측정 도구"
        }
    }

    def __init__(self):
        self.equipment: Dict[str, LabEquipment] = {}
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
    def _positive(value, label):
        value = float(value)

        if not math.isfinite(value) or value <= 0:
            raise ValueError(
                f"{label}은 0보다 커야 합니다."
            )

        return value

    def _record(self, action: str, equipment_id: str, details=None):
        self.history.append({
            "action": action,
            "equipment_id": equipment_id,
            "details": details or {}
        })

    def add_equipment(
        self,
        equipment_type: str,
        capacity_ml: float = 250.0,
        x: float = 0.0,
        y: float = 0.0
    ) -> LabEquipment:
        """새 실험 도구를 생성한다."""

        if equipment_type not in self.EQUIPMENT_TYPES:
            raise ValueError(
                f"지원하지 않는 도구입니다: {equipment_type}"
            )

        capacity = self._positive(
            capacity_ml, "용량"
        )

        x = self._finite(x, "X 좌표")
        y = self._finite(y, "Y 좌표")

        info = self.EQUIPMENT_TYPES[equipment_type]

        equipment_id = str(uuid.uuid4())

        item = LabEquipment(
            equipment_id=equipment_id,
            name=info["name"],
            category=info["category"],
            capacity_ml=capacity,
            x=x,
            y=y
        )

        self.equipment[equipment_id] = item

        self._record(
            "create",
            equipment_id,
            {"type": equipment_type}
        )

        return item

    def get_equipment(
        self,
        equipment_id: str
    ) -> LabEquipment:
        """도구 ID로 도구를 조회한다."""

        if equipment_id not in self.equipment:
            raise KeyError("해당 실험 도구를 찾을 수 없습니다.")

        return self.equipment[equipment_id]

    def move_equipment(
        self,
        equipment_id: str,
        x: float,
        y: float
    ) -> Dict:
        """실험 도구의 위치를 변경한다."""

        item = self.get_equipment(equipment_id)

        if item.is_broken:
            raise ValueError("고장 난 도구는 이동할 수 없습니다.")

        item.x = self._finite(x, "X 좌표")
        item.y = self._finite(y, "Y 좌표")

        self._record(
            "move",
            equipment_id,
            {"x": item.x, "y": item.y}
        )

        return item.to_dict()

    def add_substance(
        self,
        equipment_id: str,
        substance: str,
        volume_ml: float
    ) -> Dict:
        """용기에 물질을 추가한다."""

        item = self.get_equipment(equipment_id)

        if item.category != "용기":
            raise ValueError(
                "이 도구에는 물질을 담을 수 없습니다."
            )

        if item.is_broken:
            raise ValueError("고장 난 용기는 사용할 수 없습니다.")

        if not substance or not substance.strip():
            raise ValueError("물질 이름이 필요합니다.")

        volume = self._positive(
            volume_ml, "물질 부피"
        )

        if volume > item.remaining_capacity_ml:
            raise ValueError("용기의 남은 용량을 초과했습니다.")

        name = substance.strip()

        item.contents[name] = (
            item.contents.get(name, 0.0) + volume
        )

        item.is_clean = False

        self._record(
            "add_substance",
            equipment_id,
            {
                "substance": name,
                "volume_ml": volume
            }
        )

        return item.to_dict()

    def remove_substance(
        self,
        equipment_id: str,
        substance: str,
        volume_ml: float
    ) -> Dict:
        """용기에서 특정 물질을 꺼낸다."""

        item = self.get_equipment(equipment_id)

        volume = self._positive(
            volume_ml, "제거 부피"
        )

        if substance not in item.contents:
            raise ValueError("용기 안에 해당 물질이 없습니다.")

        if volume > item.contents[substance]:
            raise ValueError("제거할 양이 현재 양보다 많습니다.")

        item.contents[substance] -= volume

        if item.contents[substance] <= 1e-12:
            del item.contents[substance]

        self._record(
            "remove_substance",
            equipment_id,
            {
                "substance": substance,
                "volume_ml": volume
            }
        )

        return item.to_dict()

    def set_temperature(
        self,
        equipment_id: str,
        temperature_c: float
    ) -> Dict:
        """도구의 표시 온도를 설정한다."""

        item = self.get_equipment(equipment_id)

        if item.is_broken:
            raise ValueError("고장 난 도구입니다.")

        temperature = self._finite(
            temperature_c, "온도"
        )

        item.temperature_c = temperature

        self._record(
            "temperature_change",
            equipment_id,
            {"temperature_c": temperature}
        )

        return item.to_dict()

    def clean_equipment(
        self,
        equipment_id: str
    ) -> Dict:
        """도구를 비우고 깨끗한 상태로 만든다."""

        item = self.get_equipment(equipment_id)

        if item.is_broken:
            raise ValueError("고장 난 도구는 청소할 수 없습니다.")

        item.contents.clear()
        item.is_clean = True

        self._record(
            "clean",
            equipment_id
        )

        return item.to_dict()

    def break_equipment(
        self,
        equipment_id: str
    ) -> Dict:
        """도구를 사용 불가 상태로 설정한다."""

        item = self.get_equipment(equipment_id)
        item.is_broken = True

        self._record(
            "broken",
            equipment_id
        )

        return item.to_dict()

    def repair_equipment(
        self,
        equipment_id: str
    ) -> Dict:
        """도구의 고장 상태를 해제한다."""

        item = self.get_equipment(equipment_id)
        item.is_broken = False

        self._record(
            "repaired",
            equipment_id
        )

        return item.to_dict()

    def remove_equipment(
        self,
        equipment_id: str
    ) -> bool:
        """실험실에서 도구를 제거한다."""

        item = self.get_equipment(equipment_id)

        del self.equipment[equipment_id]

        self._record(
            "delete",
            equipment_id,
            {"name": item.name}
        )

        return True

    def get_all_equipment(self) -> List[Dict]:
        """모든 실험 도구를 반환한다."""

        return [
            item.to_dict()
            for item in self.equipment.values()
        ]

    def get_equipment_by_category(
        self,
        category: str
    ) -> List[Dict]:
        """카테고리별 도구를 반환한다."""

        return [
            item.to_dict()
            for item in self.equipment.values()
            if item.category == category
        ]

    def get_history(self) -> List[Dict]:
        """실험 도구 변경 기록을 반환한다."""

        return list(self.history)

    def get_summary(self) -> Dict:
        """실험 도구 전체 현황."""

        total_volume = sum(
            item.total_volume_ml
            for item in self.equipment.values()
        )

        return {
            "equipment_count": len(self.equipment),
            "container_count": sum(
                1 for item in self.equipment.values()
                if item.category == "용기"
            ),
            "broken_count": sum(
                1 for item in self.equipment.values()
                if item.is_broken
            ),
            "total_contents_volume_ml": total_volume
        }

    def clear(self):
        """실험 도구와 기록을 초기화한다."""

        self.equipment.clear()
        self.history.clear()


def create_lab_equipment_engine():
    return LabEquipmentEngine()
