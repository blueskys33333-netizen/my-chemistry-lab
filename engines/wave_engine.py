
"""
MY CHEMISTRY LAB
Wave Engine

교육용 파동 계산 엔진.

기능:
- 진폭, 진동수, 주기, 파장, 파동 속도
- 사인파 생성
- 파동의 진행과 위상
- 두 파동의 중첩
- 보강 간섭과 상쇄 간섭
- 정상파
- 도플러 효과
- 파동 에너지의 단순 비교
- 시간별 파동 데이터 생성

주의:
기본적인 선형 파동 모델이다.
복잡한 매질, 비선형 파동, 양자적 파동은
별도의 모델이 필요하다.
"""

import math


class WaveEngine:

    def __init__(self):
        self.waves = {}
        self.next_id = 1
        self.time = 0.0

    @staticmethod
    def _finite(*values):
        return all(math.isfinite(float(v)) for v in values)

    def add_wave(
        self,
        amplitude,
        frequency,
        wavelength,
        phase=0.0,
        direction=1
    ):
        """새 파동 생성."""

        if not self._finite(
            amplitude, frequency,
            wavelength, phase
        ):
            raise ValueError("파동 값은 유한한 숫자여야 합니다.")

        if amplitude < 0:
            raise ValueError("진폭은 0 이상이어야 합니다.")

        if frequency < 0:
            raise ValueError("진동수는 0 이상이어야 합니다.")

        if wavelength <= 0:
            raise ValueError("파장은 0보다 커야 합니다.")

        if direction not in (-1, 1):
            raise ValueError("진행 방향은 -1 또는 1이어야 합니다.")

        wave_id = self.next_id

        self.waves[wave_id] = {
            "id": wave_id,
            "amplitude": float(amplitude),
            "frequency": float(frequency),
            "wavelength": float(wavelength),
            "phase": float(phase),
            "direction": direction
        }

        self.next_id += 1

        return wave_id

    def remove_wave(self, wave_id):
        return self.waves.pop(wave_id, None) is not None

    def clear(self):
        self.waves.clear()
        self.next_id = 1
        self.time = 0.0

    def get_wave_speed(self, wave_id):
        """파동 속력 v = fλ."""

        wave = self._get_wave(wave_id)

        return (
            wave["frequency"]
            * wave["wavelength"]
        )

    def get_period(self, wave_id):
        """주기 T = 1/f."""

        wave = self._get_wave(wave_id)

        if wave["frequency"] == 0:
            return math.inf

        return 1.0 / wave["frequency"]

    def get_angular_frequency(self, wave_id):
        wave = self._get_wave(wave_id)

        return 2 * math.pi * wave["frequency"]

    def get_wave_number(self, wave_id):
        wave = self._get_wave(wave_id)

        return (
            2 * math.pi
            / wave["wavelength"]
        )

    def _get_wave(self, wave_id):
        if wave_id not in self.waves:
            raise KeyError("존재하지 않는 파동입니다.")

        return self.waves[wave_id]

    def calculate_wave(
        self,
        wave_id,
        x,
        time=None
    ):
        """
        y(x,t) = A sin(kx - ωt + φ)
        """

        wave = self._get_wave(wave_id)

        if time is None:
            time = self.time

        if not self._finite(x, time):
            raise ValueError("위치와 시간은 유한한 숫자여야 합니다.")

        amplitude = wave["amplitude"]
        frequency = wave["frequency"]
        wavelength = wave["wavelength"]
        phase = wave["phase"]
        direction = wave["direction"]

        k = 2 * math.pi / wavelength
        omega = 2 * math.pi * frequency

        angle = (
            direction * k * x
            - omega * time
            + phase
        )

        return amplitude * math.sin(angle)

    def calculate_total_wave(self, x, time=None):
        """모든 파동의 중첩."""

        return sum(
            self.calculate_wave(wave_id, x, time)
            for wave_id in self.waves
        )

    def generate_wave_data(
        self,
        wave_id,
        x_min=0.0,
        x_max=10.0,
        points=200,
        time=None
    ):
        """그래프용 파동 데이터."""

        if points < 2:
            raise ValueError("points는 2 이상이어야 합니다.")

        if x_max <= x_min:
            raise ValueError("x_max는 x_min보다 커야 합니다.")

        x_values = []
        y_values = []

        for i in range(points):
            x = (
                x_min
                + (x_max - x_min)
                * i / (points - 1)
            )

            x_values.append(x)
            y_values.append(
                self.calculate_wave(wave_id, x, time)
            )

        return {
            "x": x_values,
            "y": y_values
        }

    def generate_total_wave_data(
        self,
        x_min=0.0,
        x_max=10.0,
        points=200,
        time=None
    ):
        """합성 파동 그래프용 데이터."""

        if points < 2 or x_max <= x_min:
            raise ValueError("그래프 범위 또는 점 개수가 올바르지 않습니다.")

        x_values = []
        y_values = []

        for i in range(points):
            x = (
                x_min
                + (x_max - x_min)
                * i / (points - 1)
            )

            x_values.append(x)
            y_values.append(
                self.calculate_total_wave(x, time)
            )

        return {
            "x": x_values,
            "y": y_values
        }

    def calculate_interference(
        self,
        wave_a_id,
        wave_b_id,
        x,
        time=None
    ):
        """두 파동의 중첩 결과."""

        a = self.calculate_wave(
            wave_a_id, x, time
        )

        b = self.calculate_wave(
            wave_b_id, x, time
        )

        total = a + b

        if abs(total) < 1e-10:
            result = "완전 또는 거의 상쇄"

        elif a * b > 0:
            result = "보강 방향 중첩"

        else:
            result = "부분 상쇄"

        return {
            "wave_a": a,
            "wave_b": b,
            "total": total,
            "result": result
        }

    def calculate_standing_wave(
        self,
        amplitude,
        wavelength,
        frequency,
        x,
        time,
        phase=0.0
    ):
        """
        반대 방향으로 진행하는 같은 파동의
        이상적인 중첩을 이용한 정상파.
        """

        if amplitude < 0 or wavelength <= 0 or frequency < 0:
            raise ValueError("파동 매개변수가 올바르지 않습니다.")

        k = 2 * math.pi / wavelength
        omega = 2 * math.pi * frequency

        return (
            2 * amplitude
            * math.sin(k * x + phase)
            * math.cos(omega * time)
        )

    @staticmethod
    def doppler_frequency(
        source_frequency,
        wave_speed,
        observer_velocity=0.0,
        source_velocity=0.0
    ):
        """
        일직선상에서 서로 접근하는 방향을
        양수로 정의한 고전적 도플러 공식.

        f' = f(v + vo)/(v - vs)
        """

        if source_frequency < 0 or wave_speed <= 0:
            raise ValueError("진동수와 파동 속력이 올바르지 않습니다.")

        if not all(math.isfinite(float(v)) for v in (
            source_frequency,
            wave_speed,
            observer_velocity,
            source_velocity
        )):
            raise ValueError("입력값은 유한한 숫자여야 합니다.")

        denominator = wave_speed - source_velocity

        if denominator <= 0:
            raise ValueError("이 모델의 유효 범위를 벗어난 속도입니다.")

        return (
            source_frequency
            * (wave_speed + observer_velocity)
            / denominator
        )

    @staticmethod
    def calculate_intensity(amplitude):
        """같은 매질과 주파수에서 진폭 제곱에 비례하는 상대 세기."""

        if amplitude < 0:
            raise ValueError("진폭은 0 이상이어야 합니다.")

        return amplitude ** 2

    def advance_time(self, dt):
        """시뮬레이션 시간 진행."""

        if dt < 0 or not math.isfinite(dt):
            raise ValueError("시간 변화량은 0 이상의 유한한 값이어야 합니다.")

        self.time += dt
        return self.time

    def get_wave_info(self, wave_id):
        wave = self._get_wave(wave_id)

        return {
            **wave,
            "speed": self.get_wave_speed(wave_id),
            "period": self.get_period(wave_id),
            "angular_frequency": self.get_angular_frequency(wave_id),
            "wave_number": self.get_wave_number(wave_id)
        }

    def get_state(self):
        return {
            "waves": [
                dict(wave)
                for wave in self.waves.values()
            ],
            "next_id": self.next_id,
            "time": self.time
        }

    def load_state(self, state):
        """저장된 파동 상태 불러오기."""

        new_waves = {}

        for item in state.get("waves", []):
            wave_id = int(item["id"])

            if wave_id <= 0 or wave_id in new_waves:
                raise ValueError("파동 ID가 올바르지 않습니다.")

            amplitude = float(item["amplitude"])
            frequency = float(item["frequency"])
            wavelength = float(item["wavelength"])
            phase = float(item["phase"])
            direction = int(item["direction"])

            if not self._finite(
                amplitude, frequency,
                wavelength, phase
            ):
                raise ValueError("파동 데이터가 올바르지 않습니다.")

            if amplitude < 0 or frequency < 0 or wavelength <= 0:
                raise ValueError("파동 매개변수가 올바르지 않습니다.")

            if direction not in (-1, 1):
                raise ValueError("진행 방향이 올바르지 않습니다.")

            new_waves[wave_id] = {
                "id": wave_id,
                "amplitude": amplitude,
                "frequency": frequency,
                "wavelength": wavelength,
                "phase": phase,
                "direction": direction
            }

        largest_id = max(new_waves.keys(), default=0)

        next_id = max(
            int(state.get("next_id", largest_id + 1)),
            largest_id + 1
        )

        time = float(state.get("time", 0.0))

        if not math.isfinite(time):
            raise ValueError("시간 데이터가 올바르지 않습니다.")

        self.waves = new_waves
        self.next_id = next_id
        self.time = time


def create_wave_engine():
    return WaveEngine()
