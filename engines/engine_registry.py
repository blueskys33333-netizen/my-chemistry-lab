
"""
MY CHEMISTRY LAB
Engine Registry

기존 engines 폴더의 엔진을 자동으로 탐색하고
엔진 생성 함수를 찾아 등록하는 시스템.

기존 엔진 파일은 수정하지 않는다.
"""

import importlib
import inspect
import pkgutil
from pathlib import Path


class EngineRegistry:

    def __init__(self):
        self.modules = {}
        self.factories = {}
        self.instances = {}
        self.errors = {}

    # ---------------------------------
    # 엔진 모듈 자동 탐색
    # ---------------------------------

    def discover(self):

        package_path = Path(__file__).parent

        for module_info in pkgutil.iter_modules(
            [str(package_path)]
        ):

            module_name = module_info.name

            if module_name.startswith("_"):
                continue

            if module_name in (
                "engine_registry",
            ):
                continue

            full_name = f"engines.{module_name}"

            try:
                module = importlib.import_module(full_name)

                self.modules[module_name] = module

                self._find_factories(
                    module_name,
                    module
                )

            except Exception as error:

                self.errors[module_name] = str(error)

        return self.get_report()

    # ---------------------------------
    # 엔진 생성 함수 찾기
    # ---------------------------------

    def _find_factories(self, module_name, module):

        for name, function in inspect.getmembers(
            module,
            inspect.isfunction
        ):

            if not name.startswith("create_"):
                continue

            if function.__module__ != module.__name__:
                continue

            self.factories[name] = {
                "module": module_name,
                "function": function
            }

    # ---------------------------------
    # 엔진 하나 생성
    # ---------------------------------

    def create_engine(self, factory_name, **kwargs):

        if factory_name not in self.factories:
            raise KeyError(
                f"엔진 생성 함수를 찾을 수 없습니다: {factory_name}"
            )

        factory = self.factories[factory_name]["function"]

        instance = factory(**kwargs)

        self.instances[factory_name] = instance

        return instance

    # ---------------------------------
    # 생성 가능한 엔진 목록
    # ---------------------------------

    def get_available_engines(self):

        return list(self.factories.keys())

    # ---------------------------------
    # 생성된 엔진 목록
    # ---------------------------------

    def get_created_engines(self):

        return list(self.instances.keys())

    # ---------------------------------
    # 생성된 엔진 가져오기
    # ---------------------------------

    def get_engine(self, factory_name):

        return self.instances.get(factory_name)

    # ---------------------------------
    # 엔진 생성 함수 정보
    # ---------------------------------

    def get_factory_info(self):

        result = {}

        for name, info in self.factories.items():

            result[name] = {
                "module": info["module"],
                "factory": name
            }

        return result

    # ---------------------------------
    # 탐색 결과
    # ---------------------------------

    def get_report(self):

        return {
            "discovered_modules": len(self.modules),
            "available_factories": len(self.factories),
            "created_instances": len(self.instances),
            "modules": list(self.modules.keys()),
            "factories": self.get_factory_info(),
            "errors": dict(self.errors)
        }

    # ---------------------------------
    # 오류 조회
    # ---------------------------------

    def get_errors(self):

        return dict(self.errors)

    # ---------------------------------
    # 생성된 엔진 초기화
    # ---------------------------------

    def clear_instances(self):

        self.instances.clear()


def create_engine_registry():

    registry = EngineRegistry()
    registry.discover()

    return registry
