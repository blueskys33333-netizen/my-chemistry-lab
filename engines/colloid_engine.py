
"""
MY CHEMISTRY LAB
Colloid Engine

교육용 콜로이드 물리화학 엔진

기능:
- 브라운 운동 평균 제곱 변위
- 확산 계수
- Stokes-Einstein 관계
- 침강 속도
- 입자 크기 분류
- 제타 전위 기반 안정성의 개념적 평가
- 콜로이드 입자 데이터 생성
- 시간에 따른 확산 거리
"""

from dataclasses import dataclass
from typing import Dict, List
import math


@dataclass
class ColloidParticle:
    particle_id: int
    radius_m: float
    density_kg_m3: float
    position_x_m: float
    position_y_m: float
    diffusion_coefficient_m2_s: float

    def to_dict(self) -> Dict:
        return {
            "particle_id": self.particle_id,
            "radius_m": self.radius_m,
            "density_kg_m3": self.density_kg_m3,
            "position_x_m": self.position_x_m,
            "position_y_m": self.position_y_m,
            "diffusion_coefficient_m2_s": (
                self.diffusion_coefficient_m2_s
            )
        }


class ColloidEngine:
    """콜로이드 입자의 기본적인 물리적 특성을 계산한다."""

    BOLTZMANN = 1.380649e-23
    GRAVITY = 9.80665

    def __init__(self):
        self.particles: List[ColloidParticle] = []
        self.next_id = 1

    @staticmethod
    def _positive(value: float, name: str) -> float:
        value = float(value)

        if not math.isfinite(value) or value <= 0:
            raise ValueError(
                f"{name}은 0보다 큰 유한한 값이어야 합니다."
            )

        return value

    @staticmethod
    def _finite(value: float, name: str) -> float:
        value = float(value)

        if not math.isfinite(value):
            raise ValueError(
                f"{name}은 유한한 숫자여야 합니다."
            )

        return value

    def stokes_einstein(
        self,
        temperature_k: float,
        viscosity_pa_s: float,
        radius_m: float
    ) -> Dict:
        """
        Stokes-Einstein 관계.

        D = kB*T / (6*pi*eta*r)
        """

        temperature = self._positive(
            temperature_k, "온도"
        )
        viscosity = self._positive(
            viscosity_pa_s, "점도"
        )
        radius = self._positive(
            radius_m, "입자 반지름"
        )

        diffusion = (
            self.BOLTZMANN * temperature
            / (6 * math.pi * viscosity * radius)
        )

        return {
            "diffusion_coefficient_m2_s": diffusion,
            "temperature_k": temperature,
            "viscosity_pa_s": viscosity,
            "radius_m": radius
        }

    def brownian_mean_square_displacement(
        self,
        diffusion_coefficient_m2_s: float,
        time_s: float,
        dimensions: int = 3
    ) -> Dict:
        """
        브라운 운동 평균 제곱 변위.

        <r²> = 2*d*D*t
        """

        diffusion = self._positive(
            diffusion_coefficient_m2_s, "확산 계수"
        )

        time = self._non_negative(
            time_s, "시간"
        )

        if dimensions not in (1, 2, 3):
            raise ValueError(
                "차원은 1, 2, 3 중 하나여야 합니다."
            )

        msd = 2 * dimensions * diffusion * time
        rms = math.sqrt(msd)

        return {
            "mean_square_displacement_m2": msd,
            "rms_displacement_m": rms,
            "dimensions": dimensions,
            "time_s": time
        }

    @staticmethod
    def _non_negative(value: float, name: str) -> float:
        value = float(value)

        if not math.isfinite(value) or value < 0:
            raise ValueError(
                f"{name}은 0 이상의 유한한 값이어야 합니다."
            )

        return value

    def sedimentation_velocity(
        self,
        particle_radius_m: float,
        particle_density_kg_m3: float,
        fluid_density_kg_m3: float,
        viscosity_pa_s: float
    ) -> Dict:
        """
        Stokes 침강 속도.

        v = 2*r²*(rho_particle-rho_fluid)*g / (9*eta)
        """

        radius = self._positive(
            particle_radius_m, "입자 반지름"
        )
        particle_density = self._positive(
            particle_density_kg_m3, "입자 밀도"
        )
        fluid_density = self._positive(
            fluid_density_kg_m3, "유체 밀도"
        )
        viscosity = self._positive(
            viscosity_pa_s, "점도"
        )

        velocity = (
            2 * radius ** 2
            * (particle_density - fluid_density)
            * self.GRAVITY
            / (9 * viscosity)
        )

        return {
            "velocity_m_s": velocity,
            "direction": (
                "침강" if velocity > 0
                else "상승" if velocity < 0
                else "중성 부력"
            ),
            "assumption": "Stokes 저레이놀즈수 근사"
        }

    def classify_particle_size(
        self,
        diameter_nm: float
    ) -> Dict:
        """입자 크기에 따른 분산계 분류."""

        diameter = self._positive(
            diameter_nm, "입자 지름"
        )

        if diameter < 1:
            category = "분자 또는 이온 수준"
        elif diameter <= 1000:
            category = "일반적인 콜로이드 범위"
        else:
            category = "큰 분산 입자 또는 현탁액"

        return {
            "diameter_nm": diameter,
            "category": category
        }

    def evaluate_zeta_stability(
        self,
        zeta_potential_mv: float
    ) -> Dict:
        """
        제타 전위 크기에 따른 분산 안정성의 경험적 분류.

        실제 안정성은 pH, 염 농도, 표면 화학 등에 의존한다.
        """

        zeta = self._finite(
            zeta_potential_mv, "제타 전위"
        )

        magnitude = abs(zeta)

        if magnitude >= 40:
            stability = "상대적으로 높은 정전기적 안정성"
        elif magnitude >= 20:
            stability = "중간 수준의 정전기적 안정성"
        else:
            stability = "응집 가능성을 추가로 검토해야 함"

        return {
            "zeta_potential_mv": zeta,
            "absolute_value_mv": magnitude,
            "stability": stability,
            "note": (
                "제타 전위만으로 콜로이드의 전체 안정성을 "
                "확정할 수 없습니다."
            )
        }

    def calculate_total_surface_area(
        self,
        particle_count: int,
        radius_m: float
    ) -> Dict:
        """동일한 구형 입자들의 총 표면적을 계산한다."""

        if not isinstance(particle_count, int) or particle_count < 1:
            raise ValueError(
                "입자 개수는 1 이상의 정수여야 합니다."
            )

        radius = self._positive(
            radius_m, "입자 반지름"
        )

        area_per_particle = 4 * math.pi * radius ** 2
        total_area = particle_count * area_per_particle

        return {
            "particle_count": particle_count,
            "area_per_particle_m2": area_per_particle,
            "total_surface_area_m2": total_area
        }

    def create_particle(
        self,
        radius_m: float,
        density_kg_m3: float,
        temperature_k: float,
        viscosity_pa_s: float,
        position_x_m: float = 0.0,
        position_y_m: float = 0.0
    ) -> ColloidParticle:
        """콜로이드 입자 하나를 생성한다."""

        radius = self._positive(radius_m, "입자 반지름")
        density = self._positive(density_kg_m3, "입자 밀도")

        x = self._finite(position_x_m, "x 위치")
        y = self._finite(position_y_m, "y 위치")

        diffusion = self.stokes_einstein(
            temperature_k,
            viscosity_pa_s,
            radius
        )["diffusion_coefficient_m2_s"]

        particle = ColloidParticle(
            particle_id=self.next_id,
            radius_m=radius,
            density_kg_m3=density,
            position_x_m=x,
            position_y_m=y,
            diffusion_coefficient_m2_s=diffusion
        )

        self.next_id += 1
        self.particles.append(particle)

        return particle

    def calculate_diffusion_distance(
        self,
        diffusion_coefficient_m2_s: float,
        time_s: float,
        dimensions: int = 2
    ) -> Dict:
        """시간에 따른 평균 확산 거리 규모를 계산한다."""

        result = self.brownian_mean_square_displacement(
            diffusion_coefficient_m2_s,
            time_s,
            dimensions
        )

        return {
            "time_s": time_s,
            "rms_distance_m": result["rms_displacement_m"],
            "rms_distance_um": (
                result["rms_displacement_m"] * 1e6
            ),
            "dimensions": dimensions
        }

    def get_particles(self) -> List[Dict]:
        """생성된 입자 목록을 반환한다."""

        return [
            particle.to_dict()
            for particle in self.particles
        ]

    def get_summary(self) -> Dict:
        """입자 시스템 요약."""

        return {
            "particle_count": len(self.particles),
            "average_radius_m": (
                sum(p.radius_m for p in self.particles)
                / len(self.particles)
                if self.particles else None
            )
        }

    def clear(self):
        """모든 입자를 제거하고 ID를 초기화한다."""

        self.particles.clear()
        self.next_id = 1


def create_colloid_engine():
    """콜로이드 엔진 생성."""

    return ColloidEngine()
