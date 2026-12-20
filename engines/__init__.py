
"""
MY CHEMISTRY LAB
Central Engine Manager

60개 과학 엔진을 관리하는 중앙 연결 파일.
엔진을 필요할 때 불러오며, 개별 엔진의 오류를 구분한다.
"""

import importlib
import inspect


# =====================================
# 1. 전체 엔진 목록
# =====================================

ENGINE_MODULES = [
    "reaction_engine",
    "thermodynamics",
    "equilibrium",
    "gas_engine",
    "solution_engine",
    "kinetics",
    "measurement",
    "experiment_manager",
    "lab_controller",
    "micro_engine",
    "molecular_engine",
    "atomic_engine",
    "nuclear_engine",
    "quantum_engine",
    "visualization_engine",
    "material_database",
    "visualization_helpers",
    "experiment_logger",
    "plot_engine",
    "experiment_exporter",
    "simulation_clock",
    "environment_controller",
    "interaction_engine",
    "collision_engine",
    "field_engine",
    "diffusion_engine",
    "heat_transfer_engine",
    "fluid_engine",
    "particle_system",
    "force_engine",
    "electromagnetism_engine",
    "wave_engine",
    "optics_engine",
    "thermodynamic_properties",
    "phase_transition_engine",
    "phase_diagram_engine",
    "chemical_properties_engine",
    "electrochemistry_engine",
    "oxidation_reduction_engine",
    "chemical_bond_engine",
    "molecular_interaction_engine",
    "chemical_reaction_predictor",
    "crystal_structure_engine",
    "surface_chemistry_engine",
    "colloid_engine",
    "electrolyte_engine",
    "chemical_thermodynamics_engine",
    "lab_equipment_engine",
    "sensor_engine",
    "experiment_device_engine",
    "experiment_integration_engine",
    "data_analysis_engine",
    "simulation_orchestrator",
]


# =====================================
# 2. 엔진 모듈 저장소
# =====================================

_loaded_modules = {}
_engine_errors = {}


# =====================================
# 3. 엔진 이름 정리
# =====================================

def _normalize_name(name):
    """엔진 이름을 정리한다."""

    name = str(name).strip()

    if name.endswith(".py"):
        name = name[:-3]

    if name.startswith("engines."):
        name = name.split(".", 1)[1]

    return name


# =====================================
# 4. 엔진 모듈 불러오기
# =====================================

def load_engine(name):
    """
    엔진 모듈 하나를 불러온다.

    예:
        load_engine("reaction_engine")
        load_engine("micro_engine")
    """

    name = _normalize_name(name)

    if name not in ENGINE_MODULES:
        raise ValueError(
            f"등록되지 않은 엔진입니다: {name}"
        )

    if name in _loaded_modules:
        return _loaded_modules[name]

    try:
        module = importlib.import_module(
            f".{name}",
            package=__name__
        )

        _loaded_modules[name] = module
        _engine_errors.pop(name, None)

        return module

    except Exception as error:
        _engine_errors[name] = str(error)

        raise ImportError(
            f"{name} 엔진을 불러오지 못했습니다: {error}"
        ) from error


# =====================================
# 5. 엔진 생성
# =====================================

def create_engine(name, **kwargs):
    """
    엔진의 생성 함수를 찾아 객체를 만든다.

    해당 모듈에 create_로 시작하는 함수가 있으면
    그 함수를 사용한다.
    """

    name = _normalize_name(name)
    module = load_engine(name)

    preferred_factory = "create_" + name

    factory = getattr(
        module,
        preferred_factory,
        None
    )

    if not callable(factory):

        factories = [
            (factory_name, function)
            for factory_name, function
            in inspect.getmembers(module, inspect.isfunction)
            if factory_name.startswith("create_")
            and function.__module__ == module.__name__
        ]

        if factories:
            factory = factories[0][1]

    if callable(factory):
        return factory(**kwargs)

    # 생성 함수가 없으면 모듈 자체를 반환한다.
    return module


# =====================================
# 6. 전체 엔진 불러오기
# =====================================

def load_all_engines():
    """
    등록된 엔진을 모두 불러온다.

    하나가 실패해도 나머지 엔진은 계속 시도한다.
    """

    loaded = {}
    failed = {}

    for name in ENGINE_MODULES:

        try:
            loaded[name] = load_engine(name)

        except Exception as error:
            failed[name] = str(error)

    return {
        "loaded": loaded,
        "failed": failed,
        "loaded_count": len(loaded),
        "failed_count": len(failed),
        "total_count": len(ENGINE_MODULES)
    }


# =====================================
# 7. 전체 엔진 객체 생성
# =====================================

def create_all_engines():
    """
    생성 함수를 가진 엔진을 객체로 만든다.

    생성에 필요한 인자가 있는 엔진은 실패 목록에
    기록하고 나머지 엔진은 계속 처리한다.
    """

    created = {}
    failed = {}

    for name in ENGINE_MODULES:

        try:
            created[name] = create_engine(name)

        except Exception as error:
            failed[name] = str(error)

    return {
        "engines": created,
        "failed": failed,
        "created_count": len(created),
        "failed_count": len(failed)
    }


# =====================================
# 8. 엔진 목록 조회
# =====================================

def get_engine_names():
    """등록된 엔진 이름을 반환한다."""

    return list(ENGINE_MODULES)


def get_loaded_engine_names():
    """이미 불러온 엔진 이름을 반환한다."""

    return list(_loaded_modules.keys())


def get_engine_errors():
    """엔진 불러오기 오류를 반환한다."""

    return dict(_engine_errors)


# =====================================
# 9. 엔진 상태 검사
# =====================================

def check_engines():
    """
    각 엔진을 불러올 수 있는지 검사한다.
    """

    results = {}

    for name in ENGINE_MODULES:

        try:
            load_engine(name)

            results[name] = {
                "available": True,
                "error": None
            }

        except Exception as error:

            results[name] = {
                "available": False,
                "error": str(error)
            }

    available_count = sum(
        1
        for result in results.values()
        if result["available"]
    )

    return {
        "results": results,
        "total": len(results),
        "available": available_count,
        "failed": len(results) - available_count
    }


# =====================================
# 10. 이전 코드 호환성 지원
# =====================================

def __getattr__(name):
    """
    기존 코드에서 다음처럼 불러오는 경우를 지원한다.

        from engines import ReactionEngine

    필요한 모듈을 찾아 해당 이름을 반환한다.
    """

    for module_name in ENGINE_MODULES:

        try:
            module = load_engine(module_name)

            if hasattr(module, name):
                value = getattr(module, name)

                globals()[name] = value

                return value

        except Exception:
            continue

    raise AttributeError(
        f"'{name}'이라는 엔진 또는 기능을 찾을 수 없습니다."
    )


# =====================================
# 11. 공개 기능
# =====================================

__all__ = [
    "ENGINE_MODULES",
    "load_engine",
    "create_engine",
    "load_all_engines",
    "create_all_engines",
    "get_engine_names",
    "get_loaded_engine_names",
    "get_engine_errors",
    "check_engines"
]
