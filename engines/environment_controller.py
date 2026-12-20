
from typing import Dict, List, Optional
import copy


class EnvironmentController:
    """가상 실험실의 환경 조건을 관리한다."""

    def __init__(self):
        self.temperature = 298.15
        self.pressure = 101325.0
        self.electric_field = 0.0
        self.magnetic_field = 0.0
        self.gravity = 9.80665
        self.concentration = 1.0
        self.volume = 1.0
        self.light_intensity = 0.0

        self.history: List[Dict] = []

        self.temperature_range = (0.0, 10000.0)
        self.pressure_range = (0.0, 1.0e12)
        self.gravity_range = (0.0, 100000.0)

    def _record(self, variable: str, old_value, new_value):
        self.history.append({
            "variable": variable,
            "old_value": old_value,
            "new_value": new_value
        })

    def _set_value(
        self,
        variable: str,
        value: float,
        minimum: Optional[float] = None,
        maximum: Optional[float] = None
    ):
        value = float(value)

        if minimum is not None and value < minimum:
            raise ValueError(
                f"{variable} 값은 {minimum}보다 작을 수 없습니다."
            )

        if maximum is not None and value > maximum:
            raise ValueError(
                f"{variable} 값은 {maximum}보다 클 수 없습니다."
            )

        old_value = getattr(self, variable)

        setattr(self, variable, value)
        self._record(variable, old_value, value)

        return value

    def set_temperature(self, kelvin: float):
        """온도를 켈빈으로 설정."""
        return self._set_value(
            "temperature",
            kelvin,
            *self.temperature_range
        )

    def set_temperature_celsius(self, celsius: float):
        """섭씨를 켈빈으로 변환하여 설정."""
        return self.set_temperature(float(celsius) + 273.15)

    def get_temperature_celsius(self) -> float:
        return self.temperature - 273.15

    def set_pressure(self, pascal: float):
        """압력을 파스칼로 설정."""
        return self._set_value(
            "pressure",
            pascal,
            *self.pressure_range
        )

    def set_pressure_atm(self, atmosphere: float):
        """기압 단위로 압력을 설정."""
        return self.set_pressure(
            float(atmosphere) * 101325.0
        )

    def get_pressure_atm(self) -> float:
        return self.pressure / 101325.0

    def set_electric_field(self, value: float):
        """전기장 설정. 단위: V/m."""
        return self._set_value("electric_field", value)

    def set_magnetic_field(self, value: float):
        """자기장 설정. 단위: T."""
        return self._set_value("magnetic_field", value)

    def set_gravity(self, value: float):
        """중력가속도 설정. 단위: m/s²."""
        return self._set_value(
            "gravity",
            value,
            *self.gravity_range
        )

    def set_concentration(self, value: float):
        """농도 설정. 단위는 사용하는 모델에 따라 결정."""
        return self._set_value(
            "concentration",
            value,
            0.0
        )

    def set_volume(self, value: float):
        """부피 설정. 단위: L."""
        return self._set_value("volume", value, 0.0)

    def set_light_intensity(self, value: float):
        """빛의 세기 설정. 모델별 상대 단위."""
        return self._set_value(
            "light_intensity",
            value,
            0.0
        )

    def get_environment(self) -> Dict:
        """현재 전체 환경 상태."""
        return {
            "temperature_K": self.temperature,
            "temperature_C": self.get_temperature_celsius(),
            "pressure_Pa": self.pressure,
            "pressure_atm": self.get_pressure_atm(),
            "electric_field_V_m": self.electric_field,
            "magnetic_field_T": self.magnetic_field,
            "gravity_m_s2": self.gravity,
            "concentration": self.concentration,
            "volume_L": self.volume,
            "light_intensity": self.light_intensity
        }

    def get_history(self) -> List[Dict]:
        return copy.deepcopy(self.history)

    def reset(self):
        """기본 환경으로 초기화."""
        self.__init__()

    def to_dict(self) -> Dict:
        return {
            "environment": self.get_environment(),
            "history": self.get_history()
        }

    def load_dict(self, data: Dict):
        """저장된 환경 상태 불러오기."""
        environment = data.get("environment", data)

        self.set_temperature(
            environment.get("temperature_K", 298.15)
        )

        self.set_pressure(
            environment.get("pressure_Pa", 101325.0)
        )

        self.set_electric_field(
            environment.get("electric_field_V_m", 0.0)
        )

        self.set_magnetic_field(
            environment.get("magnetic_field_T", 0.0)
        )

        self.set_gravity(
            environment.get("gravity_m_s2", 9.80665)
        )

        self.set_concentration(
            environment.get("concentration", 1.0)
        )

        self.set_volume(
            environment.get("volume_L", 1.0)
        )

        self.set_light_intensity(
            environment.get("light_intensity", 0.0)
        )

        if "history" in data:
            self.history = copy.deepcopy(data["history"])

        return self.get_environment()
