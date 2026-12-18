
"""
MY CHEMISTRY LAB
Material Database

Macro Lab에서 사용하는 물질 정보 데이터베이스.
물질의 기본 물리·화학적 성질을 저장하고 검색한다.

주의:
일부 물성은 대표적인 참고값이며,
온도, 압력, 순도에 따라 달라질 수 있다.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional


class MaterialDatabase:

    def __init__(self):
        self.materials: Dict[str, Dict[str, Any]] = {}
        self._load_default_materials()

    # -------------------------------------------------
    # 기본 물질 데이터
    # -------------------------------------------------

    def _load_default_materials(self):

        data = [
            {
                "id": "water",
                "name": "물",
                "formula": "H2O",
                "category": "액체",
                "molar_mass": 18.015,
                "density": 0.997,
                "melting_point": 0.0,
                "boiling_point": 100.0,
                "state": "liquid",
                "solubility": "혼화성 물질 다수",
                "description": "대표적인 극성 용매",
                "hazard": "일반적인 실험 조건에서 낮은 위험성",
            },
            {
                "id": "ethanol",
                "name": "에탄올",
                "formula": "C2H6O",
                "category": "유기물",
                "molar_mass": 46.069,
                "density": 0.789,
                "melting_point": -114.1,
                "boiling_point": 78.4,
                "state": "liquid",
                "solubility": "물과 잘 혼합됨",
                "description": "대표적인 알코올",
                "hazard": "인화성 물질",
            },
            {
                "id": "acetone",
                "name": "아세톤",
                "formula": "C3H6O",
                "category": "액체",
                "molar_mass": 58.08,
                "density": 0.785,
                "melting_point": -94.7,
                "boiling_point": 56.1,
                "state": "liquid",
                "solubility": "물과 혼합됨",
                "description": "대표적인 케톤계 용매",
                "hazard": "인화성 및 자극성",
            },
            {
                "id": "iron",
                "name": "철",
                "formula": "Fe",
                "category": "원소",
                "molar_mass": 55.845,
                "density": 7.874,
                "melting_point": 1538.0,
                "boiling_point": 2862.0,
                "state": "solid",
                "solubility": "물에 거의 녹지 않음",
                "description": "전이금속",
                "hazard": "일반 고체 시료는 조건에 따라 취급",
            },
            {
                "id": "copper",
                "name": "구리",
                "formula": "Cu",
                "category": "원소",
                "molar_mass": 63.546,
                "density": 8.96,
                "melting_point": 1084.6,
                "boiling_point": 2562.0,
                "state": "solid",
                "solubility": "물에 거의 녹지 않음",
                "description": "전기 전도성이 높은 금속",
                "hazard": "분진과 용해성 구리 화합물은 별도 주의",
            },
            {
                "id": "aluminum",
                "name": "알루미늄",
                "formula": "Al",
                "category": "원소",
                "molar_mass": 26.982,
                "density": 2.70,
                "melting_point": 660.3,
                "boiling_point": 2519.0,
                "state": "solid",
                "solubility": "물에 거의 녹지 않음",
                "description": "가벼운 금속",
                "hazard": "분진은 위험할 수 있음",
            },
            {
                "id": "carbon",
                "name": "탄소",
                "formula": "C",
                "category": "원소",
                "molar_mass": 12.011,
                "density": 2.267,
                "melting_point": None,
                "boiling_point": 4827.0,
                "state": "solid",
                "solubility": "물에 녹지 않음",
                "description": "다양한 동소체가 존재하는 원소",
                "hazard": "동소체와 분진 상태에 따라 특성 차이",
            },
            {
                "id": "hydrochloric_acid",
                "name": "염산",
                "formula": "HCl(aq)",
                "category": "산",
                "molar_mass": 36.458,
                "density": None,
                "melting_point": None,
                "boiling_point": None,
                "state": "liquid",
                "solubility": "물과 혼합됨",
                "description": "강산 수용액",
                "hazard": "부식성 물질",
            },
            {
                "id": "acetic_acid",
                "name": "아세트산",
                "formula": "CH3COOH",
                "category": "산",
                "molar_mass": 60.052,
                "density": 1.049,
                "melting_point": 16.6,
                "boiling_point": 118.1,
                "state": "liquid",
                "solubility": "물과 혼합됨",
                "description": "약산",
                "hazard": "농도에 따라 자극성 및 부식성",
            },
            {
                "id": "sodium_hydroxide",
                "name": "수산화나트륨",
                "formula": "NaOH",
                "category": "염기",
                "molar_mass": 39.997,
                "density": 2.13,
                "melting_point": 318.0,
                "boiling_point": 1388.0,
                "state": "solid",
                "solubility": "물에 잘 녹음",
                "description": "강염기",
                "hazard": "강한 부식성",
            },
            {
                "id": "ammonia",
                "name": "암모니아",
                "formula": "NH3",
                "category": "염기",
                "molar_mass": 17.031,
                "density": None,
                "melting_point": -77.7,
                "boiling_point": -33.3,
                "state": "gas",
                "solubility": "물에 잘 녹음",
                "description": "약염기성 기체",
                "hazard": "흡입 시 유해",
            },
            {
                "id": "sodium_chloride",
                "name": "염화나트륨",
                "formula": "NaCl",
                "category": "염류",
                "molar_mass": 58.443,
                "density": 2.165,
                "melting_point": 801.0,
                "boiling_point": 1465.0,
                "state": "solid",
                "solubility": "물에 잘 녹음",
                "description": "대표적인 이온 결정",
                "hazard": "일반적인 소량 시료는 낮은 위험성",
            },
            {
                "id": "calcium_carbonate",
                "name": "탄산칼슘",
                "formula": "CaCO3",
                "category": "염류",
                "molar_mass": 100.086,
                "density": 2.71,
                "melting_point": None,
                "boiling_point": None,
                "state": "solid",
                "solubility": "물에 거의 녹지 않음",
                "description": "석회암과 대리석의 주요 성분",
                "hazard": "분진 흡입 주의",
            },
            {
                "id": "oxygen",
                "name": "산소",
                "formula": "O2",
                "category": "기체",
                "molar_mass": 31.998,
                "density": 1.429,
                "melting_point": -218.8,
                "boiling_point": -183.0,
                "state": "gas",
                "solubility": "물에 조금 녹음",
                "description": "호흡과 산화에 관여하는 기체",
                "hazard": "연소를 강하게 촉진할 수 있음",
            },
            {
                "id": "nitrogen",
                "name": "질소",
                "formula": "N2",
                "category": "기체",
                "molar_mass": 28.014,
                "density": 1.251,
                "melting_point": -210.0,
                "boiling_point": -195.8,
                "state": "gas",
                "solubility": "물에 조금 녹음",
                "description": "대기의 주요 구성 성분",
                "hazard": "고농도에서는 산소 부족 위험",
            },
            {
                "id": "carbon_dioxide",
                "name": "이산화탄소",
                "formula": "CO2",
                "category": "기체",
                "molar_mass": 44.01,
                "density": 1.977,
                "melting_point": -56.6,
                "boiling_point": None,
                "state": "gas",
                "solubility": "물에 녹아 일부 탄산 형성",
                "description": "온실기체",
                "hazard": "고농도에서는 질식 위험",
            },
            {
                "id": "glucose",
                "name": "포도당",
                "formula": "C6H12O6",
                "category": "유기물",
                "molar_mass": 180.156,
                "density": 1.54,
                "melting_point": None,
                "boiling_point": None,
                "state": "solid",
                "solubility": "물에 잘 녹음",
                "description": "대표적인 단당류",
                "hazard": "일반적인 교육용 정보",
            },
            {
                "id": "sucrose",
                "name": "설탕",
                "formula": "C12H22O11",
                "category": "유기물",
                "molar_mass": 342.296,
                "density": 1.587,
                "melting_point": None,
                "boiling_point": None,
                "state": "solid",
                "solubility": "물에 잘 녹음",
                "description": "대표적인 이당류",
                "hazard": "일반적인 교육용 정보",
            },
            {
                "id": "oil",
                "name": "식용유",
                "formula": "혼합물",
                "category": "기타",
                "molar_mass": None,
                "density": 0.92,
                "melting_point": None,
                "boiling_point": None,
                "state": "liquid",
                "solubility": "물과 혼합되지 않음",
                "description": "여러 지방산 에스터로 구성된 혼합물",
                "hazard": "가열 시 화재 주의",
            },
            {
                "id": "sugar_water",
                "name": "설탕물",
                "formula": "혼합물",
                "category": "기타",
                "molar_mass": None,
                "density": None,
                "melting_point": None,
                "boiling_point": None,
                "state": "liquid",
                "solubility": "설탕이 물에 녹은 용액",
                "description": "균일 혼합물",
                "hazard": "일반적인 교육용 정보",
            },
        ]

        for material in data:
            self.add_material(material)

    # -------------------------------------------------
    # 데이터 등록 및 수정
    # -------------------------------------------------

    def add_material(self, material: Dict[str, Any]) -> None:
        if not isinstance(material, dict):
            raise TypeError("물질 정보는 딕셔너리여야 합니다.")

        material_id = material.get("id")

        if not material_id:
            raise ValueError("물질 ID가 필요합니다.")

        required = ["name", "formula", "category", "state"]

        for field in required:
            if field not in material:
                raise ValueError(f"필수 항목이 없습니다: {field}")

        self.materials[str(material_id)] = dict(material)

    def update_material(
        self,
        material_id: str,
        updates: Dict[str, Any],
    ) -> bool:
        if material_id not in self.materials:
            return False

        self.materials[material_id].update(updates)
        return True

    def remove_material(self, material_id: str) -> bool:
        if material_id not in self.materials:
            return False

        del self.materials[material_id]
        return True

    # -------------------------------------------------
    # 물질 검색
    # -------------------------------------------------

    def get_material(
        self,
        material_id: str,
    ) -> Optional[Dict[str, Any]]:
        material = self.materials.get(material_id)

        return dict(material) if material else None

    def search_by_name(self, name: str) -> List[Dict[str, Any]]:
        keyword = name.strip().lower()

        return [
            dict(material)
            for material in self.materials.values()
            if keyword in material["name"].lower()
        ]

    def search_by_formula(self, formula: str) -> List[Dict[str, Any]]:
        keyword = formula.strip().lower()

        return [
            dict(material)
            for material in self.materials.values()
            if keyword in material["formula"].lower()
        ]

    def search_by_category(self, category: str) -> List[Dict[str, Any]]:
        return [
            dict(material)
            for material in self.materials.values()
            if material["category"] == category
        ]

    def get_all_materials(self) -> List[Dict[str, Any]]:
        return [
            dict(material)
            for material in self.materials.values()
        ]

    def get_categories(self) -> List[str]:
        return sorted({
            material["category"]
            for material in self.materials.values()
        })

    # -------------------------------------------------
    # 물성 정보
    # -------------------------------------------------

    def get_property(
        self,
        material_id: str,
        property_name: str,
    ) -> Any:
        material = self.get_material(material_id)

        if material is None:
            return None

        return material.get(property_name)

    def get_material_summary(
        self,
        material_id: str,
    ) -> Optional[Dict[str, Any]]:
        material = self.get_material(material_id)

        if material is None:
            return None

        fields = [
            "id",
            "name",
            "formula",
            "category",
            "molar_mass",
            "density",
            "melting_point",
            "boiling_point",
            "state",
            "description",
            "hazard",
        ]

        return {
            field: material.get(field)
            for field in fields
        }

    # -------------------------------------------------
    # 검색 결과 필터링
    # -------------------------------------------------

    def filter_by_state(self, state: str) -> List[Dict[str, Any]]:
        return [
            dict(material)
            for material in self.materials.values()
            if material["state"] == state
        ]

    def filter_by_molar_mass(
        self,
        minimum: float,
        maximum: float,
    ) -> List[Dict[str, Any]]:
        return [
            dict(material)
            for material in self.materials.values()
            if material.get("molar_mass") is not None
            and minimum <= material["molar_mass"] <= maximum
        ]

    def count(self) -> int:
        return len(self.materials)


def create_material_database() -> MaterialDatabase:
    """기본 물질 데이터베이스 생성."""
    return MaterialDatabase()
