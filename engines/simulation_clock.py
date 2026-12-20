
import time
from typing import Dict, List


class SimulationClock:
    """가상 실험실의 시간 흐름을 관리한다."""

    SPEED_OPTIONS = [0.25, 1.0, 2.0, 5.0, 10.0]

    def __init__(self):
        self.simulation_time = 0.0
        self.speed = 1.0
        self.running = False
        self.last_real_time = None
        self.total_real_time = 0.0
        self.history = []

    def start(self):
        """시뮬레이션 시작."""
        if not self.running:
            self.running = True
            self.last_real_time = time.monotonic()
        return self.get_status()

    def pause(self):
        """시뮬레이션 일시정지."""
        self.update()
        self.running = False
        self.last_real_time = None
        return self.get_status()

    def resume(self):
        """시뮬레이션 재개."""
        return self.start()

    def reset(self):
        """시뮬레이션 시간 초기화."""
        self.simulation_time = 0.0
        self.running = False
        self.last_real_time = None
        self.total_real_time = 0.0
        self.history.clear()
        return self.get_status()

    def set_speed(self, speed: float):
        """시간 배속 변경."""
        self.update()

        speed = float(speed)

        if speed not in self.SPEED_OPTIONS:
            raise ValueError(
                f"지원하지 않는 배속입니다. "
                f"선택 가능: {self.SPEED_OPTIONS}"
            )

        self.speed = speed
        return self.get_status()

    def update(self):
        """실제 경과 시간에 따라 가상 시간을 업데이트."""
        now = time.monotonic()

        if self.last_real_time is None:
            self.last_real_time = now
            return self.simulation_time

        elapsed = now - self.last_real_time
        self.last_real_time = now

        if self.running and elapsed > 0:
            simulated_elapsed = elapsed * self.speed

            self.simulation_time += simulated_elapsed
            self.total_real_time += elapsed

            self.history.append({
                "simulation_time": self.simulation_time,
                "real_elapsed": elapsed,
                "speed": self.speed
            })

        return self.simulation_time

    def advance(self, seconds: float):
        """시뮬레이션 시간을 직접 진행한다."""
        seconds = float(seconds)

        if seconds < 0:
            raise ValueError("시간은 음수일 수 없습니다.")

        self.simulation_time += seconds

        self.history.append({
            "simulation_time": self.simulation_time,
            "real_elapsed": 0.0,
            "speed": self.speed
        })

        return self.simulation_time

    def get_status(self) -> Dict:
        """현재 시뮬레이션 상태 반환."""
        return {
            "simulation_time": self.simulation_time,
            "speed": self.speed,
            "running": self.running,
            "total_real_time": self.total_real_time
        }

    def get_formatted_time(self) -> str:
        """초 단위 시간을 읽기 쉬운 형태로 변환."""
        seconds = int(self.simulation_time)

        days = seconds // 86400
        hours = (seconds % 86400) // 3600
        minutes = (seconds % 3600) // 60
        remaining_seconds = seconds % 60

        if days > 0:
            return (
                f"{days}일 {hours}시간 "
                f"{minutes}분 {remaining_seconds}초"
            )

        if hours > 0:
            return (
                f"{hours}시간 {minutes}분 "
                f"{remaining_seconds}초"
            )

        if minutes > 0:
            return f"{minutes}분 {remaining_seconds}초"

        return f"{remaining_seconds}초"

    def get_history(self) -> List[Dict]:
        """시간 변화 기록 반환."""
        return list(self.history)

    def to_dict(self) -> Dict:
        """현재 상태를 저장 가능한 형태로 변환."""
        return {
            "simulation_time": self.simulation_time,
            "speed": self.speed,
            "running": self.running,
            "total_real_time": self.total_real_time,
            "history": self.get_history()
        }

    def load_dict(self, data: Dict):
        """저장된 시간 상태 불러오기."""
        self.simulation_time = float(
            data.get("simulation_time", 0.0)
        )

        self.speed = float(data.get("speed", 1.0))

        if self.speed not in self.SPEED_OPTIONS:
            self.speed = 1.0

        self.running = bool(data.get("running", False))
        self.total_real_time = float(
            data.get("total_real_time", 0.0)
        )

        self.history = list(data.get("history", []))

        # 불러온 직후에는 새 기준 시각을 설정한다.
        self.last_real_time = (
            time.monotonic() if self.running else None
        )

        return self.get_status()
