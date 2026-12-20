
"""
MY CHEMISTRY LAB
Lab Runtime Engine

실험실 엔진 등록, 실행 순서, 실행 결과,
오류 및 런타임 상태를 관리한다.
"""

import copy
import time
import traceback


class LabRuntimeEngine:

    def __init__(self):

        self.engines = {}
        self.execution_order = []

        self.running = False
        self.paused = False

        self.step_count = 0
        self.runtime_time = 0.0

        self.results = []
        self.errors = []
        self.events = []

        self.max_history = 500

    # ---------------------------------
    # 내부 기록
    # ---------------------------------

    def _record_event(self, event_type, details=None):

        self.events.append({
            "type": event_type,
            "details": copy.deepcopy(details or {}),
            "timestamp": time.time()
        })

        if len(self.events) > self.max_history:
            self.events.pop(0)

    def _record_error(self, engine_name, error):

        record = {
            "engine": engine_name,
            "error": str(error),
            "timestamp": time.time()
        }

        self.errors.append(record)

        if len(self.errors) > self.max_history:
            self.errors.pop(0)

        self._record_event(
            "engine_error",
            record
        )

    # ---------------------------------
    # 엔진 등록
    # ---------------------------------

    def register_engine(
        self,
        name,
        engine,
        order=None,
        enabled=True
    ):

        if not isinstance(name, str) or not name.strip():
            raise ValueError("엔진 이름이 필요합니다.")

        if engine is None:
            raise ValueError("등록할 엔진이 없습니다.")

        name = name.strip()

        if name in self.engines:
            raise ValueError(f"이미 등록된 엔진입니다: {name}")

        self.engines[name] = {
            "instance": engine,
            "enabled": bool(enabled),
            "order": order,
            "runs": 0,
            "last_result": None,
            "last_error": None
        }

        self._rebuild_order()

        self._record_event(
            "engine_registered",
            {"name": name}
        )

        return True

    def unregister_engine(self, name):

        if name not in self.engines:
            return False

        if self.running:
            raise RuntimeError(
                "실행 중에는 엔진을 제거할 수 없습니다."
            )

        del self.engines[name]

        self._rebuild_order()

        self._record_event(
            "engine_unregistered",
            {"name": name}
        )

        return True

    # ---------------------------------
    # 실행 순서
    # ---------------------------------

    def _rebuild_order(self):

        def sort_key(name):

            order = self.engines[name]["order"]

            if order is None:
                return (1, 0, name)

            return (0, order, name)

        self.execution_order = sorted(
            self.engines.keys(),
            key=sort_key
        )

    def set_execution_order(self, names):

        if self.running:
            raise RuntimeError(
                "실행 중에는 순서를 변경할 수 없습니다."
            )

        if not isinstance(names, list):
            raise TypeError("실행 순서는 리스트여야 합니다.")

        if len(names) != len(set(names)):
            raise ValueError("중복된 엔진 이름이 있습니다.")

        unknown = [
            name for name in names
            if name not in self.engines
        ]

        if unknown:
            raise ValueError(
                f"등록되지 않은 엔진입니다: {unknown}"
            )

        remaining = [
            name for name in self.engines
            if name not in names
        ]

        self.execution_order = names + remaining

        self._record_event(
            "execution_order_changed",
            {"order": self.execution_order}
        )

        return list(self.execution_order)

    # ---------------------------------
    # 활성화 설정
    # ---------------------------------

    def set_engine_enabled(self, name, enabled):

        if self.running:
            raise RuntimeError(
                "실행 중에는 엔진 설정을 변경할 수 없습니다."
            )

        if name not in self.engines:
            return False

        self.engines[name]["enabled"] = bool(enabled)

        self._record_event(
            "engine_enabled_changed",
            {
                "name": name,
                "enabled": bool(enabled)
            }
        )

        return True

    # ---------------------------------
    # 실행 가능한 메서드 탐색
    # ---------------------------------

    @staticmethod
    def _find_method(engine):

        for method_name in (
            "step",
            "update",
            "advance",
            "tick",
            "simulate"
        ):

            method = getattr(
                engine,
                method_name,
                None
            )

            if callable(method):
                return method_name, method

        return None, None

    # ---------------------------------
    # 엔진 한 개 실행
    # ---------------------------------

    def execute_engine(
        self,
        name,
        delta_time=1.0,
        context=None
    ):

        if name not in self.engines:
            raise KeyError(f"엔진을 찾을 수 없습니다: {name}")

        record = self.engines[name]

        if not record["enabled"]:
            return {
                "success": True,
                "skipped": True,
                "reason": "disabled"
            }

        engine = record["instance"]

        method_name, method = self._find_method(engine)

        if method is None:

            return {
                "success": True,
                "skipped": True,
                "reason": "no_execution_method"
            }

        started = time.perf_counter()

        try:

            # 엔진별 입력 규격을 임의 추측하지 않는다.
            # 공통 입력 규격을 명시적으로 지원하는 엔진만 실행한다.
            result = method(
                delta_time=delta_time,
                context=context
            )

            elapsed = time.perf_counter() - started

            record["runs"] += 1
            record["last_result"] = copy.deepcopy(result)
            record["last_error"] = None

            output = {
                "success": True,
                "engine": name,
                "method": method_name,
                "result": result,
                "elapsed": elapsed
            }

            self.results.append(copy.deepcopy(output))

            if len(self.results) > self.max_history:
                self.results.pop(0)

            return output

        except Exception as error:

            elapsed = time.perf_counter() - started

            record["last_error"] = str(error)

            self._record_error(name, error)

            return {
                "success": False,
                "engine": name,
                "method": method_name,
                "error": str(error),
                "elapsed": elapsed
            }

    # ---------------------------------
    # 전체 엔진 한 단계 실행
    # ---------------------------------

    def execute_step(
        self,
        delta_time=1.0,
        context=None
    ):

        if not self.running or self.paused:
            return {
                "success": False,
                "reason": "runtime_not_active"
            }

        try:
            delta_time = float(delta_time)
        except (TypeError, ValueError):
            raise ValueError("delta_time은 숫자여야 합니다.")

        if delta_time < 0:
            raise ValueError("delta_time은 음수일 수 없습니다.")

        if delta_time != delta_time or delta_time == float("inf"):
            raise ValueError("delta_time이 유효하지 않습니다.")

        step_results = []

        for name in self.execution_order:

            if not self.running or self.paused:
                break

            result = self.execute_engine(
                name,
                delta_time,
                context
            )

            step_results.append(result)

        self.step_count += 1
        self.runtime_time += delta_time

        summary = {
            "step": self.step_count,
            "runtime_time": self.runtime_time,
            "results": step_results,
            "success": all(
                result.get("success", False)
                for result in step_results
            )
        }

        self._record_event(
            "runtime_step",
            {
                "step": self.step_count,
                "runtime_time": self.runtime_time
            }
        )

        return summary

    # ---------------------------------
    # 런타임 시작
    # ---------------------------------

    def start(self):

        if self.running:
            return False

        self.running = True
        self.paused = False

        self._record_event("runtime_started")

        return True

    # ---------------------------------
    # 런타임 일시정지
    # ---------------------------------

    def pause(self):

        if not self.running or self.paused:
            return False

        self.paused = True

        self._record_event("runtime_paused")

        return True

    # ---------------------------------
    # 런타임 재개
    # ---------------------------------

    def resume(self):

        if not self.running or not self.paused:
            return False

        self.paused = False

        self._record_event("runtime_resumed")

        return True

    # ---------------------------------
    # 런타임 종료
    # ---------------------------------

    def stop(self):

        if not self.running:
            return False

        self.running = False
        self.paused = False

        self._record_event("runtime_stopped")

        return True

    # ---------------------------------
    # 런타임 초기화
    # ---------------------------------

    def reset(self):

        if self.running:
            raise RuntimeError(
                "런타임을 먼저 종료해야 초기화할 수 있습니다."
            )

        self.step_count = 0
        self.runtime_time = 0.0

        self.results.clear()
        self.errors.clear()

        for record in self.engines.values():

            record["runs"] = 0
            record["last_result"] = None
            record["last_error"] = None

        self._record_event("runtime_reset")

        return True

    # ---------------------------------
    # 상태 조회
    # ---------------------------------

    def get_status(self):

        return {
            "running": self.running,
            "paused": self.paused,
            "step_count": self.step_count,
            "runtime_time": self.runtime_time,
            "engine_count": len(self.engines),
            "enabled_count": sum(
                1 for item in self.engines.values()
                if item["enabled"]
            ),
            "error_count": len(self.errors)
        }

    # ---------------------------------
    # 엔진 정보 조회
    # ---------------------------------

    def get_engine_info(self):

        result = {}

        for name, record in self.engines.items():

            result[name] = {
                "enabled": record["enabled"],
                "order": record["order"],
                "runs": record["runs"],
                "last_error": record["last_error"]
            }

        return result

    # ---------------------------------
    # 결과 및 오류 조회
    # ---------------------------------

    def get_results(self, limit=50):

        if isinstance(limit, bool) or not isinstance(limit, int):
            raise ValueError("limit은 정수여야 합니다.")

        if limit < 0:
            raise ValueError("limit은 음수일 수 없습니다.")

        return copy.deepcopy(
            self.results[-limit:] if limit else []
        )

    def get_errors(self, limit=50):

        if isinstance(limit, bool) or not isinstance(limit, int):
            raise ValueError("limit은 정수여야 합니다.")

        if limit < 0:
            raise ValueError("limit은 음수일 수 없습니다.")

        return copy.deepcopy(
            self.errors[-limit:] if limit else []
        )

    def get_events(self, limit=50):

        if isinstance(limit, bool) or not isinstance(limit, int):
            raise ValueError("limit은 정수여야 합니다.")

        if limit < 0:
            raise ValueError("limit은 음수일 수 없습니다.")

        return copy.deepcopy(
            self.events[-limit:] if limit else []
        )

    # ---------------------------------
    # 전체 런타임 백업
    # ---------------------------------

    def export_runtime(self):

        return {
            "status": self.get_status(),
            "execution_order": list(self.execution_order),
            "engine_info": self.get_engine_info(),
            "results": self.get_results(),
            "errors": self.get_errors(),
            "events": self.get_events()
        }


def create_lab_runtime_engine():

    return LabRuntimeEngine()
