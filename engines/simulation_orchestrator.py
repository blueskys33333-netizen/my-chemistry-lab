
"""
MY CHEMISTRY LAB
Simulation Orchestrator

여러 과학 엔진의 실행 순서와 시간 흐름을 관리하는 총괄 엔진.

주요 기능:
- 여러 엔진 등록 및 제거
- 엔진 실행 순서 관리
- 시뮬레이션 시간 관리
- 실행 / 일시정지 / 재개 / 정지
- 시뮬레이션 배속
- 여러 단계 연속 실행
- 엔진별 실행 결과 수집
- 오류 기록
- 상태 조회 및 기록 관리

주의:
각 엔진의 실제 계산 방식은 해당 엔진이 담당한다.
이 클래스는 엔진 실행을 조정하는 역할이다.
"""

import inspect
import copy
import time


class SimulationOrchestrator:

    VALID_STATUSES = {
        "idle",
        "running",
        "paused",
        "stopped",
        "error"
    }

    def __init__(self, time_step=0.01, speed=1.0):

        self.time_step = self._validate_positive(
            time_step, "time_step"
        )

        self.speed = self._validate_positive(
            speed, "speed"
        )

        self.simulation_time = 0.0
        self.step_count = 0

        self.status = "idle"

        self.engines = {}
        self.engine_order = []

        self.last_results = {}
        self.error_history = []
        self.execution_history = []

        self.created_at = time.time()
        self.last_execution_time = 0.0

        self.context = {}

    # ---------------------------------
    # 입력값 검사
    # ---------------------------------

    @staticmethod
    def _validate_positive(value, name):

        if isinstance(value, bool):
            raise ValueError(f"{name}은 양수여야 합니다.")

        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"{name}은 숫자여야 합니다.")

        if value <= 0:
            raise ValueError(f"{name}은 0보다 커야 합니다.")

        return value

    # ---------------------------------
    # 엔진 등록
    # ---------------------------------

    def register_engine(
        self,
        name,
        engine,
        step_method=None,
        enabled=True,
        order=None
    ):

        name = str(name).strip()

        if not name:
            raise ValueError("엔진 이름이 필요합니다.")

        if name in self.engines:
            raise ValueError(
                f"이미 등록된 엔진입니다: {name}"
            )

        if engine is None:
            raise ValueError("엔진 객체가 필요합니다.")

        if step_method is not None:
            if not callable(step_method):
                raise TypeError(
                    "step_method는 실행 가능한 함수여야 합니다."
                )

        self.engines[name] = {
            "engine": engine,
            "step_method": step_method,
            "enabled": bool(enabled),
            "order": 0,
            "execution_count": 0,
            "last_result": None,
            "last_error": None
        }

        if order is None:
            self.engine_order.append(name)
        else:
            if not isinstance(order, int):
                raise ValueError("order는 정수여야 합니다.")

            index = max(0, min(order, len(self.engine_order)))
            self.engine_order.insert(index, name)

        self._update_orders()

        return {
            "success": True,
            "name": name,
            "message": f"{name} 엔진이 등록되었습니다."
        }

    # ---------------------------------
    # 엔진 제거
    # ---------------------------------

    def unregister_engine(self, name):

        if name not in self.engines:
            return False

        del self.engines[name]

        if name in self.engine_order:
            self.engine_order.remove(name)

        self._update_orders()

        return True

    # ---------------------------------
    # 실행 순서 관리
    # ---------------------------------

    def _update_orders(self):

        for index, name in enumerate(self.engine_order):
            if name in self.engines:
                self.engines[name]["order"] = index

    def set_engine_order(self, order):

        if not isinstance(order, (list, tuple)):
            raise TypeError("실행 순서는 리스트여야 합니다.")

        if len(order) != len(self.engines):
            raise ValueError(
                "등록된 모든 엔진을 포함해야 합니다."
            )

        if set(order) != set(self.engines.keys()):
            raise ValueError(
                "엔진 이름이 일치하지 않습니다."
            )

        self.engine_order = list(order)

        self._update_orders()

        return list(self.engine_order)

    def get_engine_order(self):
        return list(self.engine_order)

    # ---------------------------------
    # 엔진 활성화
    # ---------------------------------

    def enable_engine(self, name):

        if name not in self.engines:
            return False

        self.engines[name]["enabled"] = True
        return True

    def disable_engine(self, name):

        if name not in self.engines:
            return False

        self.engines[name]["enabled"] = False
        return True

    # ---------------------------------
    # 시간 및 배속 설정
    # ---------------------------------

    def set_time_step(self, value):

        self.time_step = self._validate_positive(
            value, "time_step"
        )

        return self.time_step

    def set_speed(self, value):

        self.speed = self._validate_positive(
            value, "speed"
        )

        return self.speed

    def get_effective_time_step(self):

        return self.time_step * self.speed

    # ---------------------------------
    # 실행 컨텍스트
    # ---------------------------------

    def set_context(self, key, value):

        self.context[key] = value

    def update_context(self, data):

        if not isinstance(data, dict):
            raise TypeError("컨텍스트는 딕셔너리여야 합니다.")

        self.context.update(data)

    def get_context(self):

        return copy.deepcopy(self.context)

    # ---------------------------------
    # 엔진 실행 함수 결정
    # ---------------------------------

    def _get_step_function(self, engine_info):

        custom_method = engine_info["step_method"]

        if custom_method is not None:
            if isinstance(custom_method, str):
                method = getattr(
                    engine_info["engine"],
                    custom_method,
                    None
                )

                if not callable(method):
                    raise AttributeError(
                        f"실행 메서드를 찾을 수 없습니다: "
                        f"{custom_method}"
                    )

                return method

            return custom_method

        engine = engine_info["engine"]

        for method_name in (
            "step",
            "update",
            "advance",
            "tick",
            "simulate"
        ):

            method = getattr(engine, method_name, None)

            if callable(method):
                return method

        raise AttributeError(
            "실행 가능한 메서드가 없습니다. "
            "step_method를 직접 지정해 주세요."
        )

    # ---------------------------------
    # 엔진에 시간과 컨텍스트 전달
    # ---------------------------------

    def _execute_engine(self, function, dt, context):

        signature = inspect.signature(function)

        parameters = list(signature.parameters.values())

        if any(
            parameter.kind == inspect.Parameter.VAR_KEYWORD
            for parameter in parameters
        ):
            return function(dt=dt, context=context)

        if any(
            parameter.kind == inspect.Parameter.VAR_POSITIONAL
            for parameter in parameters
        ):
            return function(dt, context)

        positional = [
            parameter
            for parameter in parameters
            if parameter.kind in (
                inspect.Parameter.POSITIONAL_ONLY,
                inspect.Parameter.POSITIONAL_OR_KEYWORD
            )
        ]

        keyword_only = [
            parameter
            for parameter in parameters
            if parameter.kind == inspect.Parameter.KEYWORD_ONLY
        ]

        if len(positional) >= 2:
            return function(dt, context)

        if len(positional) == 1:

            parameter_name = positional[0].name.lower()

            if parameter_name in (
                "context",
                "ctx",
                "state",
                "environment"
            ):
                return function(context)

            return function(dt)

        kwargs = {}

        for parameter in keyword_only:

            name = parameter.name.lower()

            if name in ("dt", "delta_time", "time_step"):
                kwargs[parameter.name] = dt

            elif name in (
                "context",
                "ctx",
                "state",
                "environment"
            ):
                kwargs[parameter.name] = context

        return function(**kwargs)

    # ---------------------------------
    # 한 단계 시뮬레이션
    # ---------------------------------

    def step(self, dt=None, stop_on_error=True):

        if self.status == "stopped":
            return {
                "success": False,
                "message": "정지된 시뮬레이션입니다."
            }

        if self.status == "error":
            return {
                "success": False,
                "message": "오류 상태입니다. 초기화 후 다시 실행하세요."
            }

        if dt is None:
            dt = self.get_effective_time_step()
        else:
            dt = self._validate_positive(dt, "dt")

        results = {}
        errors = {}

        start_time = time.perf_counter()

        for name in self.engine_order:

            engine_info = self.engines[name]

            if not engine_info["enabled"]:
                continue

            try:

                function = self._get_step_function(
                    engine_info
                )

                current_context = self.get_context()

                current_context.update({
                    "simulation_time": self.simulation_time,
                    "time_step": dt,
                    "step_count": self.step_count,
                    "engine_name": name
                })

                result = self._execute_engine(
                    function,
                    dt,
                    current_context
                )

                results[name] = result

                engine_info["execution_count"] += 1
                engine_info["last_result"] = result
                engine_info["last_error"] = None

            except Exception as error:

                message = str(error)

                errors[name] = message
                engine_info["last_error"] = message

                self.error_history.append({
                    "engine": name,
                    "step": self.step_count + 1,
                    "simulation_time": self.simulation_time,
                    "error": message
                })

                if stop_on_error:
                    break

        elapsed = time.perf_counter() - start_time

        self.last_execution_time = elapsed
        self.last_results = results

        # 일부 엔진이 이미 실행되었을 수 있으므로
        # 오류가 발생해도 실제 실행 시도 시간은 기록한다.
        if results or not errors:
            self.simulation_time += dt
            self.step_count += 1

        record = {
            "step": self.step_count,
            "simulation_time": self.simulation_time,
            "dt": dt,
            "results": results,
            "errors": errors,
            "execution_time": elapsed
        }

        self.execution_history.append(record)

        if errors and stop_on_error:
            self.status = "error"

        return {
            "success": len(errors) == 0,
            "step": self.step_count,
            "simulation_time": self.simulation_time,
            "results": results,
            "errors": errors,
            "execution_time": elapsed
        }

    # ---------------------------------
    # 여러 단계 실행
    # ---------------------------------

    def run_steps(self, count, stop_on_error=True):

        if not isinstance(count, int) or count < 1:
            raise ValueError(
                "실행 단계 수는 1 이상의 정수여야 합니다."
            )

        if self.status == "stopped":
            raise RuntimeError("정지된 시뮬레이션입니다.")

        if self.status == "error":
            raise RuntimeError(
                "오류 상태입니다. 초기화 후 다시 실행하세요."
            )

        self.status = "running"

        results = []

        for _ in range(count):

            result = self.step(
                stop_on_error=stop_on_error
            )

            results.append(result)

            if not result["success"] and stop_on_error:
                break

        if self.status == "running":
            self.status = "idle"

        return {
            "success": all(
                item["success"] for item in results
            ),
            "requested_steps": count,
            "completed_steps": len(results),
            "results": results,
            "simulation_time": self.simulation_time
        }

    # ---------------------------------
    # 시뮬레이션 상태 관리
    # ---------------------------------

    def start(self):

        if self.status == "error":
            return False

        if self.status == "stopped":
            return False

        self.status = "running"
        return True

    def pause(self):

        if self.status != "running":
            return False

        self.status = "paused"
        return True

    def resume(self):

        if self.status != "paused":
            return False

        self.status = "running"
        return True

    def stop(self):

        self.status = "stopped"
        return True

    # ---------------------------------
    # 초기화
    # ---------------------------------

    def reset(self, reset_engines=False):

        self.simulation_time = 0.0
        self.step_count = 0

        self.last_results = {}
        self.last_execution_time = 0.0

        self.error_history.clear()
        self.execution_history.clear()

        self.status = "idle"

        for info in self.engines.values():

            info["execution_count"] = 0
            info["last_result"] = None
            info["last_error"] = None

            if reset_engines:

                engine = info["engine"]

                reset_method = getattr(
                    engine, "reset", None
                )

                if callable(reset_method):
                    reset_method()

        return True

    # ---------------------------------
    # 정보 조회
    # ---------------------------------

    def get_engine_status(self):

        result = {}

        for name, info in self.engines.items():

            result[name] = {
                "enabled": info["enabled"],
                "order": info["order"],
                "execution_count": info["execution_count"],
                "last_error": info["last_error"]
            }

        return result

    def get_status(self):

        return {
            "status": self.status,
            "simulation_time": self.simulation_time,
            "step_count": self.step_count,
            "time_step": self.time_step,
            "speed": self.speed,
            "effective_time_step": (
                self.get_effective_time_step()
            ),
            "registered_engines": len(self.engines),
            "enabled_engines": sum(
                1
                for info in self.engines.values()
                if info["enabled"]
            ),
            "last_execution_time": (
                self.last_execution_time
            )
        }

    def get_last_results(self):

        return copy.deepcopy(self.last_results)

    def get_error_history(self):

        return copy.deepcopy(self.error_history)

    def get_execution_history(self):

        return copy.deepcopy(self.execution_history)


def create_simulation_orchestrator(
    time_step=0.01,
    speed=1.0
):
    """시뮬레이션 총괄 엔진 생성"""

    return SimulationOrchestrator(
        time_step=time_step,
        speed=speed
    )
