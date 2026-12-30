"""Các "bộ não" của lính. Mỗi agent trả về (hành động, lý do) để người xem hiểu."""

from ..model.action import Action
from ..model.state import Cell, State
from .rng import Rng
from .rules import legal_actions, target
from .search import (
    Heuristic,
    Plan,
    Problem,
    astar,
    bfs,
    dfs,
    dfs_tree,
    greedy,
    h_manhattan,
    rescue_problem,
    ucs,
)

NAMES = {"UP": "trên", "DOWN": "dưới", "LEFT": "trái", "RIGHT": "phải"}


def side(a: Action) -> str:
    return NAMES[a.name.split("_")[1]]


def distance(a: Cell, b: Cell) -> int:
    """Khoảng cách Manhattan."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class RandomAgent:
    name = "Ngẫu nhiên"
    idea = "Chọn bừa một việc hợp lệ. Dùng làm mốc để so sánh."

    def __init__(self, rng: Rng, heuristic: Heuristic | None = None) -> None:
        self.rng = rng

    def act(self, s: State) -> tuple[Action, str]:
        return self.rng.choice(legal_actions(s)), "Chọn ngẫu nhiên."


class ReflexAgent:
    name = "Reflex"
    idea = "Phản xạ: chỉ nhìn hiện tại theo luật if-then, không nhớ, không tính trước."

    def __init__(self, rng: Rng, heuristic: Heuristic | None = None) -> None:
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


class SearchAgent:
    """Lập kế hoạch bằng một thuật toán tìm kiếm, đi theo, lửa chặn đường thì lập lại.

    Mọi agent tìm kiếm chỉ khác nhau ở hàm solve.
    """

    name = "Tìm kiếm"
    idea = ""

    def __init__(self, rng: Rng, heuristic: Heuristic = h_manhattan) -> None:
        self.rng = rng
        self.heuristic = heuristic
        self.plan = Plan()
        self.replans = 0
        self.total_expanded = 0
        self.failed_on: State | None = None

    def solve(self, problem: Problem) -> Plan:
        raise NotImplementedError

    def needs_new_plan(self, s: State) -> bool:
        """Lập lại khi hết kế hoạch, hoặc khi lửa đã bén vào đường đã định.

        Nếu lần trước tìm không ra mà bản đồ chưa đổi gì thì tìm lại cũng vô ích.
        """
        if s == self.failed_on:
            return False
        return not self.plan.actions or any(cell in s.fire for cell in self.plan.cells)

    def act(self, s: State) -> tuple[Action, str]:
        note = ""
        if self.needs_new_plan(s):
            self.plan = self.solve(rescue_problem(s))
            self.replans += 1
            self.total_expanded += self.plan.expanded
            self.failed_on = None if self.plan.found else s
            note = f"Lập kế hoạch: mở {self.plan.expanded} node. "
        if not self.plan.actions:
            for a in legal_actions(s):
                if a.kind == "spray":
                    return a, note + f"Không có đường, phun nước bên {side(a)}."
            return Action.WAIT, note + "Không có đường tới nạn nhân, đứng chờ."
        action = self.plan.actions.pop(0)
        self.plan.cells = self.plan.cells[1:]
        return action, note + f"Đi theo kế hoạch, còn {len(self.plan.actions)} bước."


class BfsAgent(SearchAgent):
    name = "BFS"
    idea = (
        "Tìm theo chiều rộng: mở hết ô cách 1 bước, rồi 2 bước, rồi 3... "
        "Luôn ra đường ít bước nhất, nhưng không biết né lửa vì không nhìn chi phí."
    )

    def solve(self, problem: Problem) -> Plan:
        return bfs(problem)


class DfsAgent(SearchAgent):
    name = "DFS"
    idea = (
        "Tìm theo chiều sâu: lao thật sâu theo một hướng rồi mới quay lại. "
        "Mở rất ít node nhưng đường tìm được thường dài hơn mức cần."
    )

    def solve(self, problem: Problem) -> Plan:
        return dfs(problem)


class DfsTreeAgent(SearchAgent):
    name = "DFS trên cây"
    idea = (
        "Giống DFS nhưng không nhớ ô đã đi qua, nên hay quay lại chỗ cũ. "
        "Cho thấy vì sao tìm kiếm trên đồ thị cần một tập các ô đã gặp."
    )

    def solve(self, problem: Problem) -> Plan:
        return dfs_tree(problem)


class UcsAgent(SearchAgent):
    name = "UCS"
    idea = (
        "Mở node có tổng chi phí đi từ đầu nhỏ nhất. Đi cạnh lửa bị tính đắt "
        "nên UCS chịu đi vòng cho an toàn. Ra đường rẻ nhất nhưng mở nhiều node."
    )

    def solve(self, problem: Problem) -> Plan:
        return ucs(problem)


class GreedyAgent(SearchAgent):
    name = "Greedy"
    idea = (
        "Chỉ nhìn heuristic: ô nào trông gần nạn nhân nhất thì mở trước. "
        "Mở rất ít node, nhưng dễ chui vào ngõ cụt và ra đường đắt hơn."
    )

    def solve(self, problem: Problem) -> Plan:
        return greedy(problem, self.heuristic)


class AStarAgent(SearchAgent):
    name = "A*"
    idea = (
        "Cộng chi phí đã đi với heuristic rồi mở node nhỏ nhất. "
        "Nếu heuristic không đoán quá thật thì ra đường rẻ như UCS mà mở ít node hơn."
    )

    def solve(self, problem: Problem) -> Plan:
        return astar(problem, self.heuristic)


AGENTS = [
    ReflexAgent,
    RandomAgent,
    BfsAgent,
    DfsAgent,
    DfsTreeAgent,
    UcsAgent,
    GreedyAgent,
    AStarAgent,
]
