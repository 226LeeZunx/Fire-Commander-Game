"""Vận hành một ván: đặt lửa, chọn chế độ, chạy/dừng, tốc độ. Không cần pygame."""

from dataclasses import replace

from ..model.state import Cell, State
from .agents import AGENTS
from .fire import FIRES, WINDS
from .rng import Rng
from .rules import is_floor, outcome, result, risk
from .search import HEURISTICS

TURNS_PER_SECOND = [2, 5, 12]
SEEDS = [1, 2, 3, 4, 5]


class Session:
    """level là màn trước khi chạy, gồm lửa đã đặt. state là màn đang chạy."""

    def __init__(self, level: State, seed: int = 1) -> None:
        self.level = level
        self.seed = seed
        self.agent_index = 0
        self.fire_index = 0
        self.wind_index = 0
        self.heuristic_index = 1
        self.speed_index = 0
        self.reset()

    @property
    def speed(self) -> int:
        return TURNS_PER_SECOND[self.speed_index]

    @property
    def wind_name(self) -> str:
        return list(WINDS)[self.wind_index]

    @property
    def heuristic_name(self) -> str:
        return list(HEURISTICS)[self.heuristic_index]

    def reset(self) -> None:
        self.running = False
        self.state = self.level
        self.agent = AGENTS[self.agent_index](Rng(self.seed), HEURISTICS[self.heuristic_name])
        self.fire = FIRES[self.fire_index]()
        self.fire_rng = Rng(self.seed + 1)
        self.reason = "Đặt lửa rồi bấm Chạy."
        self.risky_steps = 0

    def next_agent(self) -> None:
        self.agent_index = (self.agent_index + 1) % len(AGENTS)
        self.reset()

    def next_fire(self) -> None:
        self.fire_index = (self.fire_index + 1) % len(FIRES)
        self.reset()

    def next_wind(self) -> None:
        self.wind_index = (self.wind_index + 1) % len(WINDS)
        self.reset()

    def next_heuristic(self) -> None:
        self.heuristic_index = (self.heuristic_index + 1) % len(HEURISTICS)
        self.reset()

    def next_seed(self) -> None:
        self.seed = SEEDS[(SEEDS.index(self.seed) + 1) % len(SEEDS)]
        self.reset()

    def next_speed(self) -> None:
        self.speed_index = (self.speed_index + 1) % len(TURNS_PER_SECOND)

    def toggle_fire(self, cell: Cell) -> bool:
        """Đặt hoặc xóa lửa. Chỉ được làm trước lượt đầu tiên."""
        s = self.level
        occupied = cell == s.firefighter or cell in s.victims
        if self.state.turn > 0 or not is_floor(s, cell) or occupied:
            return False
        self.level = replace(s, fire=s.fire ^ {cell})
        self.reset()
        return True

    def clear_fire(self) -> None:
        self.level = replace(self.level, fire=frozenset())
        self.reset()

    def toggle_run(self) -> None:
        self.running = not self.running and outcome(self.state) == "playing"

    def step(self) -> bool:
        """Lính đi một lượt rồi lửa lan. Trả về False nếu ván đã kết thúc."""
        if outcome(self.state) != "playing":
            return False
        action, self.reason = self.agent.act(self.state)
        self.state = result(self.state, action)
        self.risky_steps += 1 if risk(self.state, self.state.firefighter) else 0
        if outcome(self.state) == "playing":
            self.state = self.fire.step(self.state, self.fire_rng, WINDS[self.wind_name])
        if outcome(self.state) != "playing":
            self.running = False
        return True

    def play(self) -> State:
        """Chạy hết ván, không cần giao diện. Dùng cho thí nghiệm."""
        while self.step():
            pass
        return self.state

    def step_once(self) -> None:
        """Nút "Từng bước": dừng tự chạy rồi đi một lượt."""
        self.running = False
        self.step()

    def tick(self) -> None:
        """View gọi đều đặn theo tốc độ đang chọn."""
        if self.running:
            self.step()
