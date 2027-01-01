"""Vận hành một ván: đặt lửa, chọn chế độ, chạy/dừng, tốc độ. Không cần pygame."""

from dataclasses import replace

from ..model.state import Cell, State
from .agents import AGENTS
from .choice import Choice
from .fire import FIRES, WINDS
from .local_search import METHODS, Breaks, plan_breaks
from .rng import Rng
from .rules import is_floor, outcome, result, risk
from .search import HEURISTICS

TURNS_PER_SECOND = [2, 5, 12]
SEED_COUNT = 5


class Session:
    """level là màn trước khi chạy, gồm lửa đã đặt. state là màn đang chạy."""

    def __init__(self, level: State, seed: int = 1) -> None:
        self.level = level
        self.state = level
        self.seed = seed
        self.agents = Choice({a.name: a for a in AGENTS})
        self.heuristics = Choice(HEURISTICS, start="Manhattan")
        self.fires = Choice({f.name: f for f in FIRES})
        self.winds = Choice(WINDS)
        self.breaks = Choice(METHODS)
        self.speeds = Choice({f"{n} lượt/giây": n for n in TURNS_PER_SECOND})
        self.cached: tuple = ()
        self.break_plan = Breaks()
        self.reset()

    @property
    def speed(self) -> int:
        return self.speeds.value

    def reset(self, note: str = "") -> None:
        """Về đầu ván, giữ nguyên lửa đã đặt và các lựa chọn."""
        was_playing = self.state.turn > 0
        self.running = False
        self.state = self.level
        self.agent = self.agents.value(Rng(self.seed), self.heuristics.value)
        self.fire = self.fires.value()
        self.fire_rng = Rng(self.seed + 1)
        self.risky_steps = 0
        self.state = replace(self.level, firebreaks=self.choose_breaks())
        if note and was_playing:
            note += " Ván chạy lại từ đầu."
        self.reason = note or "Đặt lửa rồi bấm Chạy."

    def choose_breaks(self) -> frozenset:
        """Tìm chỗ dỡ nhà. Tốn vài trăm mili giây nên nhớ lại, chỉ tính khi đầu vào đổi."""
        key = (self.level.fire, self.breaks.name, self.winds.name, self.seed)
        if key != self.cached:
            self.cached = key
            self.break_plan = plan_breaks(
                self.breaks.value, self.level, self.winds.value, self.seed
            )
        return self.break_plan.cells

    def switch(self, choice: Choice, label: str) -> None:
        """Đổi một lựa chọn rồi chạy lại ván, vì đổi giữa chừng thì không so sánh được."""
        choice.next()
        self.reset(f"Đã đổi {label} thành {choice.name}.")

    def next_agent(self) -> None:
        self.switch(self.agents, "phe lính")

    def next_heuristic(self) -> None:
        self.switch(self.heuristics, "heuristic")

    def next_fire(self) -> None:
        self.switch(self.fires, "phe lửa")

    def next_wind(self) -> None:
        self.switch(self.winds, "gió")

    def next_breaks(self) -> None:
        self.switch(self.breaks, "cách chọn hầm chắn lửa")

    def next_seed(self) -> None:
        self.seed = self.seed % SEED_COUNT + 1
        self.reset(f"Đã đổi seed thành {self.seed}.")

    def next_speed(self) -> None:
        self.speeds.next()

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
        self.reset("Đã xóa hết lửa.")

    def toggle_run(self) -> None:
        self.running = not self.running and outcome(self.state) == "playing"

    def step(self) -> bool:
        """Lính đi một lượt rồi lửa lan. Trả về False nếu ván đã kết thúc."""
        if outcome(self.state) != "playing":
            return False
        action, self.reason = self.agent.act(self.state)
        self.state = result(self.state, action)
        if action.kind == "move" and risk(self.state, self.state.firefighter):
            self.risky_steps += 1
        if outcome(self.state) == "playing":
            self.state = self.fire.step(self.state, self.fire_rng, self.winds.value)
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
