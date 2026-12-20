
"""
MY CHEMISTRY LAB
Unified Lab Controller

Micro Lab과 Macro Lab의 엔진을 통합 관리한다.
기존 엔진 파일을 수정하지 않는다.
"""

from engines.engine_registry import EngineRegistry


class UnifiedLabController:

    def __init__(self):

        self.registry = EngineRegistry()
        self.registry.discover()

        self.micro_engines = {}
        self.macro_engines = {}
        self.shared_engines = {}

        self.active_lab = "macro"

        self.experiment_data = {
            "micro": {},
            "macro": {}
        }

        self._register_default_engines()

    # ---------------------------------
    # 기본 엔진 등록
    # ---------------------------------

    def _register_default_engines(self):

        factory_names = self.registry.get_available_engines()

        for factory_name in factory_names:

            try:

                engine = self.registry.create_engine(
                    factory_name
                )

                self._classify_engine(
                    factory_name,
                    engine
                )

            except Exception as error:

                self.registry.errors[factory_name] = str(error)

    # ---------------------------------
    # 엔진 분류
    # ---------------------------------

    def _classify_engine(self, name, engine):

        lower_name = name.lower()

        micro_keywords = (
            "micro",
            "molecular",
            "atomic",
            "nuclear",
            "quantum",
            "particle",
        )

        shared_keywords = (
            "measurement",
            "experiment",
            "simulation",
            "data_analysis",
            "visualization",
            "sensor",
            "logger",
            "plot",
        )

        if any(word in lower_name for word in micro_keywords):

            self.micro_engines[name] = engine

        elif any(word in lower_name for word in shared_keywords):

            self.shared_engines[name] = engine

        else:

            self.macro_engines[name] = engine

    # ---------------------------------
    # 실험실 선택
    # ---------------------------------

    def select_lab(self, lab_name):

        lab_name = str(lab_name).lower()

        if lab_name not in ("micro", "macro"):
            raise ValueError(
                "실험실은 micro 또는 macro여야 합니다."
            )

        self.active_lab = lab_name

        return self.active_lab

    def get_active_lab(self):

        return self.active_lab

    # ---------------------------------
    # 엔진 조회
    # ---------------------------------

    def get_engine(self, name):

        if name in self.micro_engines:
            return self.micro_engines[name]

        if name in self.macro_engines:
            return self.macro_engines[name]

        if name in self.shared_engines:
            return self.shared_engines[name]

        return None

    def get_engines_for_lab(self, lab_name=None):

        lab_name = lab_name or self.active_lab

        if lab_name == "micro":
            selected = self.micro_engines

        elif lab_name == "macro":
            selected = self.macro_engines

        else:
            raise ValueError("잘못된 실험실 이름입니다.")

        result = dict(selected)
        result.update(self.shared_engines)

        return result

    # ---------------------------------
    # 엔진 목록
    # ---------------------------------

    def get_engine_names(self, lab_name=None):

        return list(
            self.get_engines_for_lab(lab_name).keys()
        )

    # ---------------------------------
    # 실험 데이터 관리
    # ---------------------------------

    def set_experiment_data(self, key, value, lab_name=None):

        lab_name = lab_name or self.active_lab

        if lab_name not in self.experiment_data:
            raise ValueError("잘못된 실험실입니다.")

        self.experiment_data[lab_name][key] = value

    def get_experiment_data(self, lab_name=None):

        lab_name = lab_name or self.active_lab

        if lab_name not in self.experiment_data:
            raise ValueError("잘못된 실험실입니다.")

        return dict(self.experiment_data[lab_name])

    def clear_experiment_data(self, lab_name=None):

        lab_name = lab_name or self.active_lab

        if lab_name not in self.experiment_data:
            raise ValueError("잘못된 실험실입니다.")

        self.experiment_data[lab_name].clear()

    # ---------------------------------
    # 엔진 상태
    # ---------------------------------

    def get_status(self):

        return {
            "active_lab": self.active_lab,
            "micro_engine_count": len(self.micro_engines),
            "macro_engine_count": len(self.macro_engines),
            "shared_engine_count": len(self.shared_engines),
            "total_engine_count": (
                len(self.micro_engines)
                + len(self.macro_engines)
                + len(self.shared_engines)
            ),
            "registry_report": self.registry.get_report()
        }

    # ---------------------------------
    # 오류 조회
    # ---------------------------------

    def get_errors(self):

        return self.registry.get_errors()

    # ---------------------------------
    # 엔진 재탐색
    # ---------------------------------

    def reload_registry(self):

        self.registry = EngineRegistry()
        self.registry.discover()

        self.micro_engines.clear()
        self.macro_engines.clear()
        self.shared_engines.clear()

        self._register_default_engines()

        return self.get_status()


def create_unified_lab_controller():

    return UnifiedLabController()
