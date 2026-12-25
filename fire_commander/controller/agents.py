"""Các "bộ não" của lính. Mỗi agent trả về (hành động, lý do) để người xem hiểu."""

from ..model.action import Action
from ..model.state import Cell, State
from .rng import Rng
from .rules import legal_actions, target

NAMES = {"UP": "trên", "DOWN": "dưới", "LEFT": "trái", "RIGHT": "phải"}


def side(a: Action) -> str:
    return NAMES[a.name.split("_")[1]]


def distance(a: Cell, b: Cell) -> int:
    """Khoảng cách Manhattan."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class RandomAgent:
    name = "Ngẫu nhiên"
    idea = "Chọn bừa một việc hợp lệ. Dùng làm mốc để so sánh."

    def __init__(self, rng: Rng) -> None:
        self.rng = rng

    def act(self, s: State) -> tuple[Action, str]:
        return self.rng.choice(legal_actions(s)), "Chọn ngẫu nhiên."


class ReflexAgent:
    name = "Reflex"
    idea = "Phản xạ: chỉ nhìn hiện tại theo luật if-then, không nhớ, không tính trước."

    def __init__(self, rng: Rng) -> None:
        self.rng = rng

    def act(self, s: State) -> tuple[Action, str]:
        legal = legal_actions(s)
        moves = [a for a in legal if a.kind == "move"]

        for a in moves:
            if target(s.firefighter, a) in s.victims:
                return a, f"Luật 1: nạn nhân ở bên {side(a)}, bước tới."
        for a in legal:
            if a.kind == "spray":
                return a, f"Luật 2: lửa ở bên {side(a)}, phun nước."
        if not moves:
            return Action.WAIT, "Không đi được, đứng chờ."

        goal = min(sorted(s.victims), key=lambda v: distance(s.firefighter, v))
        closer = [
            a
            for a in moves
            if distance(target(s.firefighter, a), goal) < distance(s.firefighter, goal)
        ]
        if closer and self.rng.random() < 0.7:
            a = self.rng.choice(closer)
            return a, f"Luật 3: đi sang {side(a)}, gần nạn nhân hơn."
        a = self.rng.choice(moves)
        return a, f"Luật 4: đi bừa sang {side(a)} để khỏi kẹt."


AGENTS = [ReflexAgent, RandomAgent]
