
"""
MY CHEMISTRY LAB
Lab Session Engine

실험 세션의 생성, 시작, 일시정지, 종료 및 기록 관리.
"""

import uuid
import copy
from datetime import datetime


class LabSessionEngine:

    VALID_LABS = ("micro", "macro")

    def __init__(self):

        self.sessions = {}
        self.active_session_id = None

    # ---------------------------------
    # 시간
    # ---------------------------------

    @staticmethod
    def _now():
        return datetime.now().isoformat(timespec="seconds")

    # ---------------------------------
    # 세션 생성
    # ---------------------------------

    def create_session(
        self,
        lab="macro",
        name="새 실험",
        description=""
    ):

        lab = str(lab).lower()

        if lab not in self.VALID_LABS:
            raise ValueError("micro 또는 macro만 사용할 수 있습니다.")

        session_id = str(uuid.uuid4())

        session = {
            "id": session_id,
            "name": str(name),
            "description": str(description),
            "lab": lab,
            "status": "created",
            "created_at": self._now(),
            "started_at": None,
            "ended_at": None,
            "data": {},
            "events": []
        }

        self.sessions[session_id] = session

        self._add_event(
            session,
            "created",
            "실험 세션이 생성되었습니다."
        )

        self.active_session_id = session_id

        return copy.deepcopy(session)

    # ---------------------------------
    # 세션 조회
    # ---------------------------------

    def get_session(self, session_id):

        session = self.sessions.get(session_id)

        if session is None:
            return None

        return copy.deepcopy(session)

    def get_active_session(self):

        if self.active_session_id is None:
            return None

        return self.get_session(
            self.active_session_id
        )

    # ---------------------------------
    # 활성 세션 변경
    # ---------------------------------

    def select_session(self, session_id):

        if session_id not in self.sessions:
            return False

        self.active_session_id = session_id

        return True

    # ---------------------------------
    # 실험 시작
    # ---------------------------------

    def start_session(self, session_id=None):

        session = self._resolve_session(session_id)

        if session is None:
            return False

        if session["status"] not in ("created", "paused"):
            return False

        session["status"] = "running"

        if session["started_at"] is None:
            session["started_at"] = self._now()

        self._add_event(
            session,
            "started",
            "실험이 시작되었습니다."
        )

        return True

    # ---------------------------------
    # 실험 일시정지
    # ---------------------------------

    def pause_session(self, session_id=None):

        session = self._resolve_session(session_id)

        if session is None:
            return False

        if session["status"] != "running":
            return False

        session["status"] = "paused"

        self._add_event(
            session,
            "paused",
            "실험이 일시정지되었습니다."
        )

        return True

    # ---------------------------------
    # 실험 재개
    # ---------------------------------

    def resume_session(self, session_id=None):

        return self.start_session(session_id)

    # ---------------------------------
    # 실험 종료
    # ---------------------------------

    def end_session(self, session_id=None):

        session = self._resolve_session(session_id)

        if session is None:
            return False

        if session["status"] == "ended":
            return False

        session["status"] = "ended"
        session["ended_at"] = self._now()

        self._add_event(
            session,
            "ended",
            "실험이 종료되었습니다."
        )

        if self.active_session_id == session["id"]:
            self.active_session_id = None

        return True

    # ---------------------------------
    # 내부 세션 조회
    # ---------------------------------

    def _resolve_session(self, session_id=None):

        if session_id is None:
            session_id = self.active_session_id

        if session_id is None:
            return None

        return self.sessions.get(session_id)

    # ---------------------------------
    # 데이터 저장
    # ---------------------------------

    def set_data(
        self,
        key,
        value,
        session_id=None
    ):

        session = self._resolve_session(session_id)

        if session is None:
            raise ValueError("활성 실험이 없습니다.")

        if session["status"] == "ended":
            raise ValueError("종료된 실험은 수정할 수 없습니다.")

        session["data"][str(key)] = copy.deepcopy(value)

        self._add_event(
            session,
            "data_updated",
            f"실험 데이터가 변경되었습니다: {key}"
        )

        return True

    # ---------------------------------
    # 데이터 조회
    # ---------------------------------

    def get_data(self, key=None, session_id=None):

        session = self._resolve_session(session_id)

        if session is None:
            return None

        if key is None:
            return copy.deepcopy(session["data"])

        return copy.deepcopy(
            session["data"].get(key)
        )

    # ---------------------------------
    # 이벤트 기록
    # ---------------------------------

    def _add_event(self, session, event_type, message):

        session["events"].append({
            "type": event_type,
            "message": message,
            "timestamp": self._now()
        })

    def add_event(
        self,
        event_type,
        message,
        session_id=None
    ):

        session = self._resolve_session(session_id)

        if session is None:
            return False

        if session["status"] == "ended":
            return False

        self._add_event(
            session,
            str(event_type),
            str(message)
        )

        return True

    # ---------------------------------
    # 세션 목록
    # ---------------------------------

    def list_sessions(self, lab=None, status=None):

        result = []

        for session in self.sessions.values():

            if lab is not None and session["lab"] != lab:
                continue

            if status is not None and session["status"] != status:
                continue

            result.append({
                "id": session["id"],
                "name": session["name"],
                "lab": session["lab"],
                "status": session["status"],
                "created_at": session["created_at"]
            })

        return result

    # ---------------------------------
    # 세션 삭제
    # ---------------------------------

    def delete_session(self, session_id):

        if session_id not in self.sessions:
            return False

        del self.sessions[session_id]

        if self.active_session_id == session_id:
            self.active_session_id = None

        return True

    # ---------------------------------
    # 세션 통계
    # ---------------------------------

    def get_statistics(self):

        sessions = list(self.sessions.values())

        return {
            "total": len(sessions),
            "created": sum(
                s["status"] == "created" for s in sessions
            ),
            "running": sum(
                s["status"] == "running" for s in sessions
            ),
            "paused": sum(
                s["status"] == "paused" for s in sessions
            ),
            "ended": sum(
                s["status"] == "ended" for s in sessions
            )
        }

    # ---------------------------------
    # 전체 초기화
    # ---------------------------------

    def clear_all(self):

        self.sessions.clear()
        self.active_session_id = None

        return True


def create_lab_session_engine():
    return LabSessionEngine()
