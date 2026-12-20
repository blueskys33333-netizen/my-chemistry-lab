
"""
MY CHEMISTRY LAB
Lab Test Engine

엔진 모듈 탐색, 생성 가능 여부, 기본 구조를 점검한다.
실제 실험이나 위험한 작업은 실행하지 않는다.
"""

import importlib
import inspect
import pkgutil
from pathlib import Path
from datetime import datetime


class LabTestEngine:

    def __init__(self):
        self.results = []
        self.test_time = None

    # ---------------------------------
    # 테스트 기록 초기화
    # ---------------------------------

    def clear_results(self):
        self.results.clear()
        self.test_time = None

    # ---------------------------------
    # 결과 기록
    # ---------------------------------

    def _record(self, name, status, message):
        self.results.append({
            "name": name,
            "status": status,
            "message": str(message)
        })

    # ---------------------------------
    # 엔진 폴더 탐색
    # ---------------------------------

    def discover_modules(self):

        package_path = Path(__file__).parent

        modules = []

        for info in pkgutil.iter_modules(
            [str(package_path)]
        ):

            if info.name.startswith("_"):
                continue

            modules.append(info.name)

        return sorted(modules)

    # ---------------------------------
    # 엔진 모듈 불러오기 검사
    # ---------------------------------

    def test_imports(self):

        self.clear_results()

        modules = self.discover_modules()

        for name in modules:

            try:
                importlib.import_module(
                    f"engines.{name}"
                )

                self._record(
                    name,
                    "PASS",
                    "모듈 불러오기 성공"
                )

            except Exception as error:

                self._record(
                    name,
                    "FAIL",
                    error
                )

        self.test_time = datetime.now().isoformat()

        return self.get_report()

    # ---------------------------------
    # 생성 함수 검사
    # ---------------------------------

    def test_factories(self):

        modules = self.discover_modules()

        for module_name in modules:

            try:

                module = importlib.import_module(
                    f"engines.{module_name}"
                )

                for name, function in inspect.getmembers(
                    module,
                    inspect.isfunction
                ):

                    if not name.startswith("create_"):
                        continue

                    if function.__module__ != module.__name__:
                        continue

                    try:

                        signature = inspect.signature(function)

                        required = [
                            parameter
                            for parameter in signature.parameters.values()
                            if parameter.default is inspect.Parameter.empty
                            and parameter.kind in (
                                inspect.Parameter.POSITIONAL_ONLY,
                                inspect.Parameter.POSITIONAL_OR_KEYWORD
                            )
                        ]

                        if required:

                            self._record(
                                name,
                                "SKIP",
                                "필수 입력값이 있어 자동 생성하지 않았습니다."
                            )

                            continue

                        instance = function()

                        if instance is None:

                            self._record(
                                name,
                                "FAIL",
                                "생성 함수가 None을 반환했습니다."
                            )

                        else:

                            self._record(
                                name,
                                "PASS",
                                "엔진 생성 성공"
                            )

                    except Exception as error:

                        self._record(
                            name,
                            "FAIL",
                            error
                        )

            except Exception as error:

                self._record(
                    module_name,
                    "FAIL",
                    error
                )

        self.test_time = datetime.now().isoformat()

        return self.get_report()

    # ---------------------------------
    # 클래스 구조 검사
    # ---------------------------------

    def inspect_engine_classes(self):

        modules = self.discover_modules()

        class_results = []

        for module_name in modules:

            try:

                module = importlib.import_module(
                    f"engines.{module_name}"
                )

                for name, cls in inspect.getmembers(
                    module,
                    inspect.isclass
                ):

                    if cls.__module__ != module.__name__:
                        continue

                    class_results.append({
                        "module": module_name,
                        "class": name,
                        "has_reset": callable(
                            getattr(cls, "reset", None)
                        ),
                        "has_step": callable(
                            getattr(cls, "step", None)
                        ),
                        "has_update": callable(
                            getattr(cls, "update", None)
                        )
                    })

            except Exception as error:

                class_results.append({
                    "module": module_name,
                    "error": str(error)
                })

        return class_results

    # ---------------------------------
    # 전체 검사
    # ---------------------------------

    def run_all_tests(self):

        self.clear_results()

        self.test_imports()
        self.test_factories()

        return self.get_report()

    # ---------------------------------
    # 테스트 결과 요약
    # ---------------------------------

    def get_report(self):

        passed = sum(
            1 for item in self.results
            if item["status"] == "PASS"
        )

        failed = sum(
            1 for item in self.results
            if item["status"] == "FAIL"
        )

        skipped = sum(
            1 for item in self.results
            if item["status"] == "SKIP"
        )

        total = len(self.results)

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "success_rate": (
                round(passed / total * 100, 2)
                if total else 0
            ),
            "test_time": self.test_time,
            "results": list(self.results)
        }

    # ---------------------------------
    # 실패 항목 조회
    # ---------------------------------

    def get_failures(self):

        return [
            item for item in self.results
            if item["status"] == "FAIL"
        ]

    # ---------------------------------
    # 성공 여부
    # ---------------------------------

    def is_healthy(self):

        return (
            len(self.results) > 0
            and len(self.get_failures()) == 0
        )


def create_lab_test_engine():
    return LabTestEngine()
