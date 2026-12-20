
"""
MY CHEMISTRY LAB
Lab Interaction Engine

실험실 물체 선택, 이동, 복사, 삭제,
잠금 및 배치 기능을 관리한다.
"""

import copy
import uuid
import math


class LabInteractionEngine:

    def __init__(self):

        self.selected_id = None
        self.clipboard = None
        self.dragging = False
        self.drag_offset = {"x": 0.0, "y": 0.0}

        self.history = []
        self.max_history = 100

    # ---------------------------------
    # 입력 검증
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
            raise ValueError(f"{name}은 유효하지 않습니다.")

        return value

    @staticmethod
    def _get_objects(workspace):

        if not isinstance(workspace, dict):
            raise TypeError("작업 공간 데이터가 잘못되었습니다.")

        objects = workspace.get("objects")

        if not isinstance(objects, dict):
            raise ValueError("작업 공간에 objects 사전이 필요합니다.")

        return objects

    def _save_history(self, workspace):

        snapshot = copy.deepcopy(workspace)

        self.history.append(snapshot)

        if len(self.history) > self.max_history:
            self.history.pop(0)

    # ---------------------------------
    # 물체 선택
    # ---------------------------------

    def select_object(self, workspace, object_id):

        objects = self._get_objects(workspace)

        if object_id not in objects:
            self.selected_id = None
            return {
                "success": False,
                "message": "물체를 찾을 수 없습니다."
            }

        self.selected_id = object_id
        workspace["selection"] = object_id

        return {
            "success": True,
            "selected_id": object_id
        }

    def deselect(self, workspace):

        self.selected_id = None
        workspace["selection"] = None

        return True

    # ---------------------------------
    # 새 물체 배치
    # ---------------------------------

    def add_object(
        self,
        workspace,
        name,
        category="material",
        x=0,
        y=0,
        properties=None
    ):

        objects = self._get_objects(workspace)

        x = self._number(x, "x")
        y = self._number(y, "y")

        self._save_history(workspace)

        object_id = str(uuid.uuid4())

        obj = {
            "id": object_id,
            "name": str(name),
            "category": str(category),
            "position": {
                "x": x,
                "y": y
            },
            "properties": copy.deepcopy(
                properties or {}
            ),
            "visible": True,
            "locked": False
        }

        objects[object_id] = obj

        self.selected_id = object_id
        workspace["selection"] = object_id

        return copy.deepcopy(obj)

    # ---------------------------------
    # 물체 이동
    # ---------------------------------

    def move_object(
        self,
        workspace,
        object_id,
        x,
        y
    ):

        objects = self._get_objects(workspace)

        if object_id not in objects:
            return False

        obj = objects[object_id]

        if obj.get("locked", False):
            return False

        x = self._number(x, "x")
        y = self._number(y, "y")

        self._save_history(workspace)

        obj["position"]["x"] = x
        obj["position"]["y"] = y

        return True

    # ---------------------------------
    # 드래그 시작
    # ---------------------------------

    def begin_drag(
        self,
        workspace,
        object_id,
        mouse_x,
        mouse_y
    ):

        objects = self._get_objects(workspace)

        if object_id not in objects:
            return False

        obj = objects[object_id]

        if obj.get("locked", False):
            return False

        mouse_x = self._number(mouse_x, "mouse_x")
        mouse_y = self._number(mouse_y, "mouse_y")

        position = obj["position"]

        self.select_object(workspace, object_id)

        self.drag_offset = {
            "x": position["x"] - mouse_x,
            "y": position["y"] - mouse_y
        }

        self.dragging = True

        return True

    # ---------------------------------
    # 드래그 중 이동
    # ---------------------------------

    def update_drag(
        self,
        workspace,
        mouse_x,
        mouse_y
    ):

        if not self.dragging:
            return False

        if self.selected_id is None:
            return False

        mouse_x = self._number(mouse_x, "mouse_x")
        mouse_y = self._number(mouse_y, "mouse_y")

        x = mouse_x + self.drag_offset["x"]
        y = mouse_y + self.drag_offset["y"]

        objects = self._get_objects(workspace)

        if self.selected_id not in objects:
            return False

        obj = objects[self.selected_id]

        if obj.get("locked", False):
            return False

        obj["position"]["x"] = x
        obj["position"]["y"] = y

        return True

    # ---------------------------------
    # 드래그 종료
    # ---------------------------------

    def end_drag(self):

        self.dragging = False

        return True

    # ---------------------------------
    # 물체 삭제
    # ---------------------------------

    def delete_object(self, workspace, object_id):

        objects = self._get_objects(workspace)

        if object_id not in objects:
            return False

        if objects[object_id].get("locked", False):
            return False

        self._save_history(workspace)

        del objects[object_id]

        if self.selected_id == object_id:
            self.selected_id = None
            workspace["selection"] = None

        return True

    # ---------------------------------
    # 물체 복사
    # ---------------------------------

    def copy_object(self, workspace, object_id):

        objects = self._get_objects(workspace)

        if object_id not in objects:
            return False

        self.clipboard = copy.deepcopy(
            objects[object_id]
        )

        return True

    # ---------------------------------
    # 물체 붙여넣기
    # ---------------------------------

    def paste_object(
        self,
        workspace,
        x=None,
        y=None
    ):

        if self.clipboard is None:
            return None

        objects = self._get_objects(workspace)

        self._save_history(workspace)

        new_obj = copy.deepcopy(self.clipboard)

        new_id = str(uuid.uuid4())

        new_obj["id"] = new_id

        position = new_obj.setdefault(
            "position",
            {"x": 0, "y": 0}
        )

        if x is None:
            x = position.get("x", 0) + 10

        if y is None:
            y = position.get("y", 0) + 10

        position["x"] = self._number(x, "x")
        position["y"] = self._number(y, "y")

        new_obj["locked"] = False

        objects[new_id] = new_obj

        self.selected_id = new_id
        workspace["selection"] = new_id

        return copy.deepcopy(new_obj)

    # ---------------------------------
    # 물체 잠금
    # ---------------------------------

    def set_locked(self, workspace, object_id, locked=True):

        objects = self._get_objects(workspace)

        if object_id not in objects:
            return False

        self._save_history(workspace)

        objects[object_id]["locked"] = bool(locked)

        return True

    # ---------------------------------
    # 물체 표시 / 숨김
    # ---------------------------------

    def set_visible(self, workspace, object_id, visible=True):

        objects = self._get_objects(workspace)

        if object_id not in objects:
            return False

        self._save_history(workspace)

        objects[object_id]["visible"] = bool(visible)

        return True

    # ---------------------------------
    # 물체 속성 수정
    # ---------------------------------

    def update_properties(
        self,
        workspace,
        object_id,
        properties
    ):

        objects = self._get_objects(workspace)

        if object_id not in objects:
            return False

        if not isinstance(properties, dict):
            raise TypeError("속성은 사전 형태여야 합니다.")

        if objects[object_id].get("locked", False):
            return False

        self._save_history(workspace)

        objects[object_id].setdefault(
            "properties",
            {}
        ).update(copy.deepcopy(properties))

        return True

    # ---------------------------------
    # 실행 취소
    # ---------------------------------

    def undo(self, workspace):

        if not self.history:
            return False

        previous = self.history.pop()

        workspace.clear()
        workspace.update(copy.deepcopy(previous))

        self.selected_id = workspace.get("selection")
        self.dragging = False

        return True

    # ---------------------------------
    # 물체 목록
    # ---------------------------------

    def get_objects(self, workspace):

        objects = self._get_objects(workspace)

        return copy.deepcopy(
            list(objects.values())
        )

    # ---------------------------------
    # 현재 선택 정보
    # ---------------------------------

    def get_selection(self, workspace):

        objects = self._get_objects(workspace)

        if self.selected_id not in objects:
            return None

        return copy.deepcopy(
            objects[self.selected_id]
        )


def create_lab_interaction_engine():

    return LabInteractionEngine()
