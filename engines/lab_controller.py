
"""
MY CHEMISTRY LAB
통합 실험실 엔진 관리자

Micro Lab과 Macro Lab에서 공통으로 사용할
시뮬레이션 엔진들을 초기화하고 관리한다.
"""

from . import (
    create_default_engine,
    create_thermodynamics_engine,
    create_equilibrium_engine,
    create_gas_engine,
    create_solution_engine,
    create_kinetics_engine,
    create_measurement_engine,
    create_experiment_manager,
)


class LabController:
    """실험실의 여러 계산 엔진을 통합 관리한다."""

    def __init__(self):
        self.reaction = create_default_engine()
        self.thermodynamics = create_thermodynamics_engine()
        self.equilibrium = create_equilibrium_engine()
        self.gas = create_gas_engine()
        self.solution = create_solution_engine()
        self.kinetics = create_kinetics_engine()
        self.measurement = create_measurement_engine()
        self.experiments = create_experiment_manager()

    def get_engine(self, name):
        """이름으로 엔진을 가져온다."""

        engines = {
            "reaction": self.reaction,
            "thermodynamics": self.thermodynamics,
            "equilibrium": self.equilibrium,
            "gas": self.gas,
            "solution": self.solution,
            "kinetics": self.kinetics,
            "measurement": self.measurement,
            "experiments": self.experiments,
        }

        return engines.get(name)

    def get_engine_status(self):
        """초기화된 엔진 목록을 반환한다."""

        return {
            "reaction": self.reaction is not None,
            "thermodynamics": self.thermodynamics is not None,
            "equilibrium": self.equilibrium is not None,
            "gas": self.gas is not None,
            "solution": self.solution is not None,
            "kinetics": self.kinetics is not None,
            "measurement": self.measurement is not None,
            "experiments": self.experiments is not None,
        }


def create_lab_controller():
    """통합 실험실 관리자를 생성한다."""
    return LabController()
