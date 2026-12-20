
"""
MY CHEMISTRY LAB
Lab System Integration

작업 공간, 상호작용, 시각화, 검증 및 상태 엔진 통합.
"""

from .lab_workspace_engine import LabWorkspaceEngine
from .lab_visual_engine import LabVisualEngine
from .lab_interaction_engine import LabInteractionEngine
from .lab_validation_engine import LabValidationEngine
from .lab_state_engine import LabStateEngine


class LabSystem:

    def __init__(self):

        self.workspace = LabWorkspaceEngine()
        self.visual = LabVisualEngine()
        self.interaction = LabInteractionEngine()
        self.validation = LabValidationEngine()
        self.state = LabStateEngine()

        self.history_lab = "micro"

    # ----------------------------------------
    # 내부 작업 공간 관리
    # ----------------------------------------

    def _get_lab(self, lab=None):

        return lab or self.state.get_active_lab()

    def _get_workspace(self, lab=None):

        lab = self._get_lab(lab)

        return self.workspace.get_workspace(lab)

    def _save_workspace(self, data, lab=None):

        lab = self._get_lab(lab)

        return self.workspace.restore_workspace(
            data,
            lab
        )

    def _sync_selection(self, lab=None):

        lab = self._get_lab(lab)
        selected = self.workspace.get_selected_object(lab)

        if selected is None:
            self.state.clear_selected_object()
        else:
            self.state.set_selected_object(selected["id"])

    # ----------------------------------------
    # 실험실 선택
    # ----------------------------------------

    def select_lab(self, lab):

        lab = str(lab).lower()

        if lab not in ("micro", "macro"):
            raise ValueError("micro 또는 macro만 선택할 수 있습니다.")

        if lab != self.history_lab:

            self.interaction.history.clear()
            self.interaction.dragging = False
            self.interaction.selected_id = None
            self.history_lab = lab

        self.workspace.select_lab(lab)
        self.state.set_active_lab(lab)

        self._sync_selection(lab)

        return lab

    # ----------------------------------------
    # 물질 및 도구 배치
    # ----------------------------------------

    def add_object(
        self,
        name,
        category="material",
        x=0,
        y=0,
        properties=None,
        lab=None
    ):

        lab = self._get_lab(lab)
        data = self._get_workspace(lab)

        obj = self.interaction.add_object(
            data,
            name,
            category,
            x,
            y,
            properties
        )

        self._save_workspace(data, lab)
        self.state.set_selected_object(obj["id"])

        return obj

    # ----------------------------------------
    # 물체 이동
    # ----------------------------------------

    def move_object(self, object_id, x, y, lab=None):

        lab = self._get_lab(lab)
        data = self._get_workspace(lab)

        result = self.interaction.move_object(
            data,
            object_id,
            x,
            y
        )

        if result:
            self._save_workspace(data, lab)

        return result

    # ----------------------------------------
    # 물체 선택
    # ----------------------------------------

    def select_object(self, object_id, lab=None):

        lab = self._get_lab(lab)
        data = self._get_workspace(lab)

        result = self.interaction.select_object(
            data,
            object_id
        )

        # 실제 성공 여부를 확인한다.
        success = (
            isinstance(result, dict)
            and result.get("success") is True
        )

        if success:

            self._save_workspace(data, lab)
            self.state.set_selected_object(object_id)

        return success

    def deselect_object(self, lab=None):

        lab = self._get_lab(lab)
        data = self._get_workspace(lab)

        self.interaction.deselect(data)

        self._save_workspace(data, lab)
        self.state.clear_selected_object()

        return True

    # ----------------------------------------
    # 드래그 시작
    # ----------------------------------------

    def begin_drag(
        self,
        object_id,
        mouse_x,
        mouse_y,
        lab=None
    ):

        lab = self._get_lab(lab)
        data = self._get_workspace(lab)

        obj = data["objects"].get(object_id)

        if obj is None or obj.get("locked", False):
            return False

        # 드래그 시작 전 상태를 실행 취소 기록에 저장한다.
        self.interaction._save_history(data)

        result = self.interaction.begin_drag(
            data,
            object_id,
            mouse_x,
            mouse_y
        )

        if result:

            self._save_workspace(data, lab)
            self.state.set_selected_object(object_id)

        else:

            if self.interaction.history:
                self.interaction.history.pop()

        return result

    # ----------------------------------------
    # 드래그 이동
    # ----------------------------------------

    def update_drag(self, mouse_x, mouse_y, lab=None):

        lab = self._get_lab(lab)
        data = self._get_workspace(lab)

        result = self.interaction.update_drag(
            data,
            mouse_x,
            mouse_y
        )

        if result:
            self._save_workspace(data, lab)

        return result

    # ----------------------------------------
    # 드래그 종료
    # ----------------------------------------

    def end_drag(self):

        return self.interaction.end_drag()

    # ----------------------------------------
    # 물체 삭제
    # ----------------------------------------

    def delete_object(self, object_id, lab=None):

        lab = self._get_lab(lab)
        data = self._get_workspace(lab)

        result = self.interaction.delete_object(
            data,
            object_id
        )

        if result:

            self._save_workspace(data, lab)
            self._sync_selection(lab)

        return result

    # ----------------------------------------
    # 복사
    # ----------------------------------------

    def copy_object(self, object_id, lab=None):

        lab = self._get_lab(lab)
        data = self._get_workspace(lab)

        return self.interaction.copy_object(
            data,
            object_id
        )

    # ----------------------------------------
    # 붙여넣기
    # ----------------------------------------

    def paste_object(self, x=None, y=None, lab=None):

        lab = self._get_lab(lab)
        data = self._get_workspace(lab)

        obj = self.interaction.paste_object(
            data,
            x,
            y
        )

        if obj is not None:

            self._save_workspace(data, lab)
            self.state.set_selected_object(obj["id"])

        return obj

    # ----------------------------------------
    # 잠금
    # ----------------------------------------

    def set_locked(self, object_id, locked=True, lab=None):

        lab = self._get_lab(lab)
        data = self._get_workspace(lab)

        result = self.interaction.set_locked(
            data,
            object_id,
            locked
        )

        if result:
            self._save_workspace(data, lab)

        return result

    # ----------------------------------------
    # 표시 및 숨김
    # ----------------------------------------

    def set_visible(self, object_id, visible=True, lab=None):

        lab = self._get_lab(lab)
        data = self._get_workspace(lab)

        result = self.interaction.set_visible(
            data,
            object_id,
            visible
        )

        if result:
            self._save_workspace(data, lab)

        return result

    # ----------------------------------------
    # 속성 수정
    # ----------------------------------------

    def update_properties(
        self,
        object_id,
        properties,
        lab=None
    ):

        lab = self._get_lab(lab)
        data = self._get_workspace(lab)

        result = self.interaction.update_properties(
            data,
            object_id,
            properties
        )

        if result:
            self._save_workspace(data, lab)

        return result

    # ----------------------------------------
    # 실행 취소
    # ----------------------------------------

    def undo(self, lab=None):

        lab = self._get_lab(lab)

        if lab != self.history_lab:
            return False

        data = self._get_workspace(lab)

        result = self.interaction.undo(data)

        if result:

            self._save_workspace(data, lab)

            self._sync_selection(lab)

        return result

    # ----------------------------------------
    # 화면 확대 및 이동
    # ----------------------------------------

    def set_viewport(
        self,
        x=None,
        y=None,
        zoom=None,
        lab=None
    ):

        lab = self._get_lab(lab)

        return self.workspace.set_viewport(
            x=x,
            y=y,
            zoom=zoom,
            lab=lab
        )

    # ----------------------------------------
    # 격자 설정
    # ----------------------------------------

    def set_grid(self, enabled, lab=None):

        lab = self._get_lab(lab)

        return self.workspace.set_grid(
            enabled,
            lab
        )

    # ----------------------------------------
    # 물체 목록
    # ----------------------------------------

    def get_objects(self, lab=None):

        return self.workspace.get_all_objects(
            self._get_lab(lab)
        )

    def get_selected_object(self, lab=None):

        return self.workspace.get_selected_object(
            self._get_lab(lab)
        )

    # ----------------------------------------
    # 화면 시각화
    # ----------------------------------------

    def render(self, lab=None):

        lab = self._get_lab(lab)
        data = self._get_workspace(lab)

        report = self.validation.validate_workspace(data)

        if not report["valid"]:

            return {
                "success": False,
                "errors": report["errors"],
                "warnings": report["warnings"]
            }

        result = self.visual.render_workspace_data(data)

        result["visuals"] = self.visual.highlight_selection(
            result["visuals"],
            data.get("selection")
        )

        result["bounds"] = self.visual.calculate_bounds(
            result["visuals"]
        )

        result["success"] = True
        result["validation"] = report

        return result

    # ----------------------------------------
    # 환경 설정
    # ----------------------------------------

    def update_environment(self, values):

        report = self.validation.validate_environment(values)

        if not report["valid"]:

            raise ValueError(
                "; ".join(report["errors"])
            )

        return self.state.update_environment(values)

    # ----------------------------------------
    # 환경 조회
    # ----------------------------------------

    def get_environment(self):

        return self.state.get_environment()

    # ----------------------------------------
    # 상태 조회
    # ----------------------------------------

    def get_status(self):

        return {
            "state": self.state.get_status_summary(),
            "micro": self.workspace.get_statistics("micro"),
            "macro": self.workspace.get_statistics("macro")
        }

    # ----------------------------------------
    # 전체 데이터 검사
    # ----------------------------------------

    def validate(self, lab=None):

        lab = self._get_lab(lab)
        data = self._get_workspace(lab)

        return self.validation.validate_all(
            workspace=data,
            environment=self.state.get_environment()
        )

    # ----------------------------------------
    # 작업 공간 초기화
    # ----------------------------------------

    def clear_workspace(self, lab=None):

        lab = self._get_lab(lab)

        self.workspace.clear_workspace(lab)

        self.interaction.history.clear()
        self.interaction.selected_id = None
        self.interaction.dragging = False
        self.interaction.clipboard = None

        self.state.clear_selected_object()

        self.history_lab = lab

        return True


def create_lab_system():

    return LabSystem()
