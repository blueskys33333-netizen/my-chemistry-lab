
"""
MY CHEMISTRY LAB
Thermodynamic Properties Engine

교육용 열역학 계산 엔진.

기능:
- 열용량
- 비열
- 내부에너지 변화
- 엔탈피 변화
- 엔트로피 변화
- 깁스 자유에너지
- 열역학적 평형 판정
- 반응의 자발성 판단
- 열효율
- 카르노 기관 효율
- 열팽창

단위:
- 에너지: J
- 온도: K
- 압력: Pa
- 부피: m^3
- 물질량: mol
- 열용량: J/K
- 엔트로피: J/(mol·K)

주의:
일부 계산은 이상적인 조건을 가정한다.
실제 물질의 열역학적 성질은 온도와 압력에 따라 달라진다.
"""

import math


class ThermodynamicProperties:

    R = 8.314462618
    SIGMA = 5.670374419e-8

    @staticmethod
    def _validate_finite(*values):
        if not all(math.isfinite(float(v)) for v in values):
            raise ValueError("모든 입력값은 유한한 숫자여야 합니다.")

    @staticmethod
    def heat_capacity(mass, specific_heat):
        """열용량 C = mc."""

        if mass <= 0 or specific_heat <= 0:
            raise ValueError("질량과 비열은 양수여야 합니다.")

        return mass * specific_heat

    @staticmethod
    def heat_energy(mass, specific_heat, temperature_change):
        """열량 Q = mcΔT."""

        ThermodynamicProperties._validate_finite(
            mass, specific_heat, temperature_change
        )

        if mass <= 0 or specific_heat <= 0:
            raise ValueError("질량과 비열은 양수여야 합니다.")

        return mass * specific_heat * temperature_change

    @staticmethod
    def internal_energy_change(
        moles,
        molar_heat_capacity,
        temperature_change
    ):
        """이상적인 일정 열용량 모델의 ΔU."""

        if moles <= 0 or molar_heat_capacity <= 0:
            raise ValueError("물질량과 열용량은 양수여야 합니다.")

        ThermodynamicProperties._validate_finite(
            moles,
            molar_heat_capacity,
            temperature_change
        )

        return (
            moles
            * molar_heat_capacity
            * temperature_change
        )

    @staticmethod
    def enthalpy_change(
        moles,
        molar_enthalpy_change
    ):
        """반응 또는 과정의 엔탈피 변화."""

        if moles < 0:
            raise ValueError("물질량은 0 이상이어야 합니다.")

        ThermodynamicProperties._validate_finite(
            moles,
            molar_enthalpy_change
        )

        return moles * molar_enthalpy_change

    @staticmethod
    def entropy_change(
        heat_transfer,
        temperature
    ):
        """가역적인 등온 열전달의 엔트로피 변화."""

        if temperature <= 0:
            raise ValueError("절대온도는 0 K보다 커야 합니다.")

        ThermodynamicProperties._validate_finite(
            heat_transfer,
            temperature
        )

        return heat_transfer / temperature

    @staticmethod
    def entropy_from_heat_capacity(
        molar_heat_capacity,
        initial_temperature,
        final_temperature,
        moles=1.0
    ):
        """
        일정한 몰 열용량을 가정한 엔트로피 변화.

        ΔS = nCp ln(T2/T1)
        """

        if min(
            molar_heat_capacity,
            initial_temperature,
            final_temperature,
            moles
        ) <= 0:
            raise ValueError("입력값은 모두 양수여야 합니다.")

        return (
            moles
            * molar_heat_capacity
            * math.log(
                final_temperature / initial_temperature
            )
        )

    @staticmethod
    def gibbs_free_energy(
        enthalpy_change,
        temperature,
        entropy_change
    ):
        """깁스 자유에너지 ΔG = ΔH - TΔS."""

        if temperature <= 0:
            raise ValueError("온도는 0 K보다 커야 합니다.")

        ThermodynamicProperties._validate_finite(
            enthalpy_change,
            temperature,
            entropy_change
        )

        return (
            enthalpy_change
            - temperature * entropy_change
        )

    @staticmethod
    def spontaneity(gibbs_energy):
        """깁스 자유에너지에 따른 자발성 판단."""

        if gibbs_energy < -1e-9:
            return "열역학적으로 정방향 자발 가능"

        if gibbs_energy > 1e-9:
            return "열역학적으로 정방향 자발적이지 않음"

        return "평형에 가까운 상태"

    @staticmethod
    def carnot_efficiency(
        hot_temperature,
        cold_temperature
    ):
        """카르노 기관의 최대 효율."""

        if hot_temperature <= 0 or cold_temperature < 0:
            raise ValueError("절대온도가 올바르지 않습니다.")

        if cold_temperature >= hot_temperature:
            raise ValueError("고온 열원은 저온 열원보다 높아야 합니다.")

        return (
            1 - cold_temperature / hot_temperature
        )

    @staticmethod
    def thermal_efficiency(
        useful_energy,
        input_energy
    ):
        """실제 열기관 효율."""

        if input_energy <= 0:
            raise ValueError("입력 에너지는 양수여야 합니다.")

        if useful_energy < 0:
            raise ValueError("유효 에너지는 0 이상이어야 합니다.")

        if useful_energy > input_energy:
            raise ValueError("유효 에너지는 입력 에너지보다 클 수 없습니다.")

        return useful_energy / input_energy

    @staticmethod
    def thermal_expansion(
        original_length,
        expansion_coefficient,
        temperature_change
    ):
        """선형 열팽창 ΔL = αLΔT."""

        if original_length <= 0 or expansion_coefficient < 0:
            raise ValueError("길이는 양수, 팽창계수는 0 이상이어야 합니다.")

        ThermodynamicProperties._validate_finite(
            original_length,
            expansion_coefficient,
            temperature_change
        )

        change = (
            expansion_coefficient
            * original_length
            * temperature_change
        )

        return {
            "change": change,
            "final_length": original_length + change
        }

    @staticmethod
    def ideal_gas_internal_energy(
        moles,
        degrees_of_freedom,
        temperature
    ):
        """
        이상기체 내부에너지.

        U = (f/2)nRT
        """

        if moles <= 0 or degrees_of_freedom <= 0 or temperature <= 0:
            raise ValueError("입력값은 모두 양수여야 합니다.")

        R = ThermodynamicProperties.R

        return (
            degrees_of_freedom
            / 2
            * moles
            * R
            * temperature
        )

    @staticmethod
    def ideal_gas_entropy_change(
        moles,
        cv_molar,
        initial_temperature,
        final_temperature,
        initial_volume,
        final_volume
    ):
        """
        이상기체의 엔트로피 변화.

        ΔS = nCv ln(T2/T1) + nR ln(V2/V1)
        """

        values = (
            moles,
            cv_molar,
            initial_temperature,
            final_temperature,
            initial_volume,
            final_volume
        )

        ThermodynamicProperties._validate_finite(*values)

        if min(values) <= 0:
            raise ValueError("모든 입력값은 양수여야 합니다.")

        R = ThermodynamicProperties.R

        return (
            moles
            * cv_molar
            * math.log(
                final_temperature / initial_temperature
            )
            + moles * R * math.log(
                final_volume / initial_volume
            )
        )

    @staticmethod
    def radiation_power(
        emissivity,
        area,
        temperature,
        surroundings_temperature=0.0
    ):
        """
        스테판-볼츠만 법칙에 따른
        순복사 에너지 전달률.
        """

        if not 0 <= emissivity <= 1:
            raise ValueError("방사율은 0~1이어야 합니다.")

        if area < 0 or temperature < 0 or surroundings_temperature < 0:
            raise ValueError("면적과 절대온도는 0 이상이어야 합니다.")

        sigma = ThermodynamicProperties.SIGMA

        return (
            emissivity
            * sigma
            * area
            * (
                temperature ** 4
                - surroundings_temperature ** 4
            )
        )

    @staticmethod
    def classify_gibbs_energy(gibbs_energy):
        return {
            "gibbs_energy": gibbs_energy,
            "interpretation": ThermodynamicProperties.spontaneity(
                gibbs_energy
            )
        }


def create_thermodynamic_properties():
    return ThermodynamicProperties()
