
"""
MY CHEMISTRY LAB
Optics Engine

기하광학 교육용 계산 엔진.

기능:
- 빛의 반사
- 스넬의 법칙
- 전반사 판정
- 임계각 계산
- 평면거울
- 오목거울과 볼록거울
- 볼록렌즈와 오목렌즈
- 렌즈 방정식
- 배율 계산
- 빛의 경로 데이터 생성

단위:
- 거리: m
- 각도: degree
- 굴절률: 무차원

주의:
기본적인 기하광학 모델이다.
회절, 간섭, 편광, 파동광학은 별도 모델이 필요하다.
"""

import math


class OpticsEngine:

    def __init__(self):
        self.rays = []

    @staticmethod
    def _finite(*values):
        return all(math.isfinite(float(v)) for v in values)

    @staticmethod
    def _normalize(vector):
        length = math.sqrt(
            sum(component ** 2 for component in vector)
        )

        if length == 0:
            raise ValueError("영벡터는 사용할 수 없습니다.")

        return tuple(
            component / length
            for component in vector
        )

    @staticmethod
    def _dot(a, b):
        return sum(
            x * y for x, y in zip(a, b)
        )

    @staticmethod
    def _validate_index(index):
        if not math.isfinite(float(index)) or index <= 0:
            raise ValueError("굴절률은 0보다 커야 합니다.")

    def add_ray(self, origin, direction, intensity=1.0):
        """광선 추가."""

        if len(origin) != 2 or len(direction) != 2:
            raise ValueError("2차원 벡터를 입력해야 합니다.")

        if not self._finite(*origin, *direction, intensity):
            raise ValueError("광선 데이터가 올바르지 않습니다.")

        if intensity < 0:
            raise ValueError("빛의 세기는 0 이상이어야 합니다.")

        normalized = self._normalize(direction)

        ray = {
            "origin": tuple(map(float, origin)),
            "direction": normalized,
            "intensity": float(intensity)
        }

        self.rays.append(ray)
        return len(self.rays) - 1

    def clear_rays(self):
        self.rays.clear()

    def reflection(self, incident, normal):
        """
        반사 방향:
        r = d - 2(d·n)n
        """

        if len(incident) != 2 or len(normal) != 2:
            raise ValueError("2차원 벡터를 입력해야 합니다.")

        d = self._normalize(incident)
        n = self._normalize(normal)

        dot = self._dot(d, n)

        reflected = (
            d[0] - 2 * dot * n[0],
            d[1] - 2 * dot * n[1]
        )

        return self._normalize(reflected)

    def refraction(
        self,
        incident,
        normal,
        n1,
        n2
    ):
        """
        스넬의 법칙을 이용한 굴절.

        입력 벡터:
        - incident: 경계면으로 향하는 입사 방향
        - normal: 입사 매질 쪽을 향하는 법선

        전반사이면 None 반환.
        """

        if len(incident) != 2 or len(normal) != 2:
            raise ValueError("2차원 벡터를 입력해야 합니다.")

        self._validate_index(n1)
        self._validate_index(n2)

        d = self._normalize(incident)
        n = self._normalize(normal)

        cos_i = -self._dot(d, n)

        # 법선이 반대 방향이면 뒤집기
        if cos_i < 0:
            n = (-n[0], -n[1])
            cos_i = -self._dot(d, n)

        eta = n1 / n2

        sin_squared_t = (
            eta ** 2
            * (1 - cos_i ** 2)
        )

        if sin_squared_t > 1:
            return None

        cos_t = math.sqrt(
            max(0.0, 1 - sin_squared_t)
        )

        refracted = (
            eta * d[0]
            + (eta * cos_i - cos_t) * n[0],

            eta * d[1]
            + (eta * cos_i - cos_t) * n[1]
        )

        return self._normalize(refracted)

    def critical_angle(self, n1, n2):
        """전반사가 가능한 경우 임계각 계산."""

        self._validate_index(n1)
        self._validate_index(n2)

        if n1 <= n2:
            return None

        return math.degrees(
            math.asin(n2 / n1)
        )

    def reflect_ray(self, ray_index, normal):
        """저장된 광선을 반사."""

        ray = self.rays[ray_index]

        direction = self.reflection(
            ray["direction"],
            normal
        )

        return {
            "origin": ray["origin"],
            "direction": direction,
            "intensity": ray["intensity"]
        }

    def refract_ray(
        self,
        ray_index,
        normal,
        n1,
        n2
    ):
        """저장된 광선을 굴절."""

        ray = self.rays[ray_index]

        direction = self.refraction(
            ray["direction"],
            normal,
            n1,
            n2
        )

        if direction is None:
            return {
                "total_internal_reflection": True,
                "reflected_direction": self.reflection(
                    ray["direction"],
                    normal
                )
            }

        return {
            "total_internal_reflection": False,
            "origin": ray["origin"],
            "direction": direction,
            "intensity": ray["intensity"]
        }

    @staticmethod
    def mirror_image(object_distance, focal_length):
        """
        거울 방정식:
        1/f = 1/do + 1/di
        """

        if focal_length == 0:
            raise ValueError("초점거리는 0일 수 없습니다.")

        if object_distance == 0:
            raise ValueError("물체 거리는 0일 수 없습니다.")

        denominator = (
            1 / focal_length
            - 1 / object_distance
        )

        if abs(denominator) < 1e-12:
            image_distance = math.inf
        else:
            image_distance = 1 / denominator

        if math.isinf(image_distance):
            magnification = 0.0
        else:
            magnification = (
                -image_distance / object_distance
            )

        return {
            "image_distance": image_distance,
            "magnification": magnification,
            "real_image": (
                image_distance > 0
                if math.isfinite(image_distance)
                else False
            )
        }

    @staticmethod
    def lens_image(object_distance, focal_length):
        """
        얇은 렌즈 방정식:
        1/f = 1/do + 1/di
        """

        return OpticsEngine.mirror_image(
            object_distance,
            focal_length
        )

    @staticmethod
    def lens_power(focal_length):
        """렌즈의 굴절력: P = 1/f."""

        if focal_length == 0:
            raise ValueError("초점거리는 0일 수 없습니다.")

        return 1 / focal_length

    @staticmethod
    def magnification(object_height, image_height=None,
                      object_distance=None,
                      image_distance=None):
        """상의 배율 계산."""

        if image_height is not None:
            if object_height == 0:
                raise ValueError("물체 높이는 0일 수 없습니다.")

            return image_height / object_height

        if object_distance is not None and image_distance is not None:
            if object_distance == 0:
                raise ValueError("물체 거리는 0일 수 없습니다.")

            return -image_distance / object_distance

        raise ValueError("높이 또는 거리 정보를 입력해야 합니다.")

    @staticmethod
    def calculate_image_height(object_height, magnification):
        if not math.isfinite(float(object_height)) or not math.isfinite(float(magnification)):
            raise ValueError("입력값이 올바르지 않습니다.")

        return object_height * magnification

    @staticmethod
    def ray_endpoint(origin, direction, distance):
        """광선의 끝점 계산."""

        if distance < 0 or not math.isfinite(float(distance)):
            raise ValueError("거리는 0 이상의 유한한 값이어야 합니다.")

        direction = OpticsEngine._normalize(direction)

        return (
            origin[0] + direction[0] * distance,
            origin[1] + direction[1] * distance
        )

    def get_ray_data(self):
        return [
            {
                "origin": list(ray["origin"]),
                "direction": list(ray["direction"]),
                "intensity": ray["intensity"]
            }
            for ray in self.rays
        ]

    def get_state(self):
        return {
            "rays": self.get_ray_data()
        }

    def load_state(self, state):
        """저장된 광선 데이터 불러오기."""

        new_rays = []

        for ray in state.get("rays", []):
            origin = ray["origin"]
            direction = ray["direction"]
            intensity = float(ray["intensity"])

            if len(origin) != 2 or len(direction) != 2:
                raise ValueError("광선 벡터 크기가 올바르지 않습니다.")

            if not self._finite(*origin, *direction, intensity):
                raise ValueError("광선 데이터가 올바르지 않습니다.")

            if intensity < 0:
                raise ValueError("빛의 세기는 0 이상이어야 합니다.")

            new_rays.append({
                "origin": tuple(map(float, origin)),
                "direction": self._normalize(direction),
                "intensity": intensity
            })

        self.rays = new_rays


def create_optics_engine():
    return OpticsEngine()
