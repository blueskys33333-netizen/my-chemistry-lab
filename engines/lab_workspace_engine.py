
"""
MY CHEMISTRY LAB
Lab Workspace Engine

실험실 작업 공간과 물질, 도구의 배치 상태를 관리한다.
좌표는 화면 픽셀이 아닌 가상 공간 좌표이다.
"""

import uuid
import copy
import math


class LabWorkspaceEngine:

    VALID_LABS = ("micro", "macro")

    def __init__(self):

        self.workspaces = {
            "micro": self._create_workspace("micro"),
            "macro": self._create_workspace("macro")
        }

        self.active_lab = "macro"

    # ---------------------------------
    # 작업 공간 생성
    # ---------------------------------

    def _create_workspace(self, lab):

        return {
            "lab": lab,
            "objects": {},
            "viewport": {
                "x": 0.0,
                "y": 0.0,
                "zoom": 1.0
            },
            "selection": None,
            "grid_enabled": True
        }

    # ---------------------------------
    # 실험실 선택
    # ---------------------------------

    def select_lab(self, lab):

        lab = str(lab).lower()

        if lab not in self.VALID_LABS:
            raise ValueError("micro 또는 macro만 가능합니다.")

        self.active_lab = lab

        return lab

    def _get_workspace(self, lab=None):

        lab = lab or self.active_lab

        if lab not in self.workspaces:
            raise ValueError("작업 공간을 찾을 수 없습니다.")

        return self.workspaces[lab]

    # ---------------------------------
    # 좌표 검사
    # ---------------------------------

    @staticmethod
    def _number(value, name):

        if isinstance(value, bool):
            raise ValueError(f"{name}은 숫자여야 합니다.")

        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"{name}은 숫자여야 합니다.")

        if not math.isfinite(value):
            raise ValueError(f"{name}은 유효한 숫자여야 합니다.")

        return value

    # ---------------------------------
    # 물질 및 도구 배치
    # ---------------------------------

    def add_object(
        self,
        name,
        category="material",
        x=0,
        y=0,
        properties=None,
        lab=None
    ):

        workspace = self._get_workspace(lab)

        object_id = str(uuid.uuid4())

        obj = {
            "id": object_id,
            "name": str(name),
            "category": str(category),
            "position": {
                "x": self._number(x, "x"),
                "y": self._number(y, "y")
            },
            "properties": copy.deepcopy(properties or {}),
            "visible": True,
            "locked": False
        }

        workspace["objects"][object_id] = obj

        return copy.deepcopy(obj)

    # ---------------------------------
    # 물체 조회
    # ---------------------------------

    def get_object(self, object_id, lab=None):

        workspace = self._get_workspace(lab)

        obj = workspace["objects"].get(object_id)

        if obj is None:
            return None

        return copy.deepcopy(obj)

    def get_all_objects(self, lab=None):

        workspace = self._get_workspace(lab)

        return copy.deepcopy(
            list(workspace["objects"].values())
        )

    # ---------------------------------
    # 물체 이동
    # ---------------------------------

    def move_object(
        self,
        object_id,
        x,
        y,
        lab=None
    ):

        workspace = self._get_workspace(lab)

        obj = workspace["objects"].get(object_id)

        if obj is None:
            return False

        if obj["locked"]:
            return False

        obj["position"]["x"] = self._number(x, "x")
        obj["position"]["y"] = self._number(y, "y")

        return True

    # ---------------------------------
    # 물체 잠금
    # ---------------------------------

    def lock_object(self, object_id, locked=True, lab=None):

        workspace = self._get_workspace(lab)

        obj = workspace["objects"].get(object_id)

        if obj is None:
            return False

        obj["locked"] = bool(locked)

        return True

    # ---------------------------------
    # 물체 표시
    # ---------------------------------

    def set_visibility(self, object_id, visible=True, lab=None):

        workspace = self._get_workspace(lab)

        obj = workspace["objects"].get(object_id)

        if obj is None:
            return False

        obj["visible"] = bool(visible)

        return True

    # ---------------------------------
    # 물체 속성 변경
    # ---------------------------------

    def update_properties(
        self,
        object_id,
        properties,
        lab=None
    ):

        if not isinstance(properties, dict):
            raise TypeError("속성은 딕셔너리여야 합니다.")

        workspace = self._get_workspace(lab)

        obj = workspace["objects"].get(object_id)

        if obj is None:
            return False

        obj["properties"].update(
            copy.deepcopy(properties)
        )

        return True

    # ---------------------------------
    # 물체 삭제
    # ---------------------------------

    def remove_object(self, object_id, lab=None):

        workspace = self._get_workspace(lab)

        if object_id not in workspace["objects"]:
            return False

        del workspace["objects"][object_id]

        if workspace["selection"] == object_id:
            workspace["selection"] = None

        return True

    # ---------------------------------
    # 물체 선택
    # ---------------------------------

    def select_object(self, object_id=None, lab=None):

        workspace = self._get_workspace(lab)

        if object_id is not None:
            if object_id not in workspace["objects"]:
                return False

        workspace["selection"] = object_id

        return True

    def get_selected_object(self, lab=None):

        workspace = self._get_workspace(lab)

        object_id = workspace["selection"]

        if object_id is None:
            return None

        return self.get_object(object_id, lab)

    # ---------------------------------
    # 화면 확대 및 이동
    # ---------------------------------

    def set_viewport(
        self,
        x=None,
        y=None,
        zoom=None,
        lab=None
    ):

        workspace = self._get_workspace(lab)
        viewport = workspace["viewport"]

        if x is not None:
            viewport["x"] = self._number(x, "x")

        if y is not None:
            viewport["y"] = self._number(y, "y")

        if zoom is not None:

            zoom = self._number(zoom, "zoom")

            if zoom <= 0:
                raise ValueError("확대 비율은 0보다 커야 합니다.")

            viewport["zoom"] = zoom

        return copy.deepcopy(viewport)

    def get_viewport(self, lab=None):

        workspace = self._get_workspace(lab)

        return copy.deepcopy(workspace["viewport"])

    # ---------------------------------
    # 격자 설정
    # ---------------------------------

    def set_grid(self, enabled, lab=None):

        workspace = self._get_workspace(lab)

        workspace["grid_enabled"] = bool(enabled)

        return workspace["grid_enabled"]

    # ---------------------------------
    # 물체 검색
    # ---------------------------------

    def search_objects(self, keyword, lab=None):

        workspace = self._get_workspace(lab)

        keyword = str(keyword).lower()

        return [
            copy.deepcopy(obj)
            for obj in workspace["objects"].values()
            if keyword in obj["name"].lower()
        ]

    # ---------------------------------
    # 카테고리별 개수
    # ---------------------------------

    def count_by_category(self, lab=None):

        workspace = self._get_workspace(lab)

        counts = {}

        for obj in workspace["objects"].values():

            category = obj["category"]

            counts[category] = counts.get(category, 0) + 1

        return counts

    # ---------------------------------
    # 작업 공간 전체 조회
    # ---------------------------------

    def get_workspace(self, lab=None):

        workspace = self._get_workspace(lab)

        return copy.deepcopy(workspace)

    # ---------------------------------
    # 작업 공간 초기화
    # ---------------------------------

    def clear_workspace(self, lab=None):

        lab = lab or self.active_lab

        self.workspaces[lab] = self._create_workspace(lab)

        return True

    # ---------------------------------
    # 작업 공간 복원
    # ---------------------------------

    def restore_workspace(self, data, lab=None):

        lab = lab or self.active_lab

        if lab not in self.VALID_LABS:
            raise ValueError("잘못된 실험실입니다.")

        if not isinstance(data, dict):
            raise TypeError("작업 공간 데이터가 잘못되었습니다.")

        if data.get("lab") != lab:
            raise ValueError("실험실 종류가 일치하지 않습니다.")

        objects = data.get("objects")

        if not isinstance(objects, dict):
            raise ValueError("물체 데이터가 잘못되었습니다.")

        for object_id, obj in objects.items():

            if not isinstance(obj, dict):
                raise ValueError("물체 형식이 잘못되었습니다.")

            if obj.get("id") != object_id:
                raise ValueError("물체 ID가 일치하지 않습니다.")

            position = obj.get("position", {})

            self._number(position.get("x"), "x")
            self._number(position.get("y"), "y")

        viewport = data.get("viewport", {})
        zoom = self._number(
            viewport.get("zoom", 1.0),
            "zoom"
        )

        if zoom <= 0:
            raise ValueError("확대 비율은 0보다 커야 합니다.")

        restored = copy.deepcopy(data)

        selected = restored.get("selection")

        if selected is not None and selected not in objects:
            raise ValueError("선택된 물체가 존재하지 않습니다.")

        self.workspaces[lab] = restored

        return True

    # ---------------------------------
    # 통계
    # ---------------------------------

    def get_statistics(self, lab=None):

        workspace = self._get_workspace(lab)

        objects = list(workspace["objects"].values())

        return {
            "lab": workspace["lab"],
            "total_objects": len(objects),
            "visible_objects": sum(
                obj["visible"] for obj in objects
            ),
            "locked_objects": sum(
                obj["locked"] for obj in objects
            ),
            "categories": self.count_by_category(lab)
        }


def create_lab_workspace_engine():

    return LabWorkspaceEngine()
