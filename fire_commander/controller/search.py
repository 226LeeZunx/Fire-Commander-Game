"""Chương 3: tìm kiếm. Problem, Node, và BFS, DFS, UCS, Greedy, A*.

Mọi thuật toán gọi chung một hàm search. Khác biệt duy nhất giữa chúng là
frontier: lấy node nào ra khỏi hàng chờ trước.
"""

import heapq
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field

from ..model.action import Action
from ..model.state import Cell, State
from .rules import legal_actions, result, risk

Heuristic = Callable[[State, "Problem"], float]

DANGER = 4
NODE_BUDGET = 1500
TREE_DEPTH_LIMIT = 25


@dataclass(frozen=True)
class Node:
    state: State
    parent: "Node | None" = None
    action: Action | None = None
    path_cost: float = 0.0
    depth: int = 0

    def trace(self) -> tuple[list[Action], list[Cell]]:
        """Đường từ gốc tới node này: các hành động, và các ô đi qua."""
        actions, cells, node = [], [self.state.firefighter], self
        while node.parent is not None:
            actions.append(node.action)
            node = node.parent
            cells.append(node.state.firefighter)
        return actions[::-1], cells[::-1]


def danger_cost(s: State, a: Action, nxt: State) -> float:
    """Đi một ô mất 1. Bước vào nhà gỗ đang kề lửa thì mất thêm, vì có thể bị lửa bắt."""
    return 1.0 + DANGER * risk(nxt, nxt.firefighter)


@dataclass(frozen=True)
class Problem:
    """Đi từ initial_state tới một trong các ô targets, mỗi bước mất step_cost."""

    initial_state: State
    targets: frozenset[Cell]
    step_cost: Callable[[State, Action, State], float] = danger_cost

    def goal_test(self, s: State) -> bool:
        return s.firefighter in self.targets

    def successors(self, node: Node) -> list[Node]:
        children = []
        for a in legal_actions(node.state):
            if a.kind != "move":
                continue
            nxt = result(node.state, a)
            cost = node.path_cost + self.step_cost(node.state, a, nxt)
            children.append(Node(nxt, node, a, cost, node.depth + 1))
        return children


def rescue_problem(s: State) -> Problem:
    """Bài toán của lính: đi tới ô của một nạn nhân bất kỳ."""
    return Problem(s, s.victims)


@dataclass
class Plan:
    """Kết quả một lần tìm kiếm, gồm cả số liệu để so sánh thuật toán."""

    actions: list[Action] = field(default_factory=list)
    cells: list[Cell] = field(default_factory=list)
    expanded_cells: set[Cell] = field(default_factory=set)
    expanded: int = 0
    generated: int = 0
    max_frontier: int = 0
    cost: float = 0.0
    milliseconds: float = 0.0
    found: bool = False


class Fifo:
    """Hàng đợi: vào trước ra trước. Dùng cho BFS."""

    def __init__(self) -> None:
        self.items: deque[Node] = deque()

    def push(self, node: Node) -> None:
        self.items.append(node)

    def pop(self) -> Node:
        return self.items.popleft()

    def __len__(self) -> int:
        return len(self.items)


class Lifo(Fifo):
    """Ngăn xếp: vào sau ra trước. Dùng cho DFS."""

    def pop(self) -> Node:
        return self.items.pop()


class Cheapest:
    """Hàng đợi ưu tiên: node có key nhỏ nhất ra trước. Dùng cho UCS, Greedy, A*."""

    def __init__(self, key: Callable[[Node], float]) -> None:
        self.key = key
        self.items: list[tuple[float, int, Node]] = []
        self.count = 0

    def push(self, node: Node) -> None:
        self.count += 1
        heapq.heappush(self.items, (self.key(node), self.count, node))

    def pop(self) -> Node:
        return heapq.heappop(self.items)[2]

    def __len__(self) -> int:
        return len(self.items)


def search(problem: Problem, frontier, remember: bool = True, depth_limit: int | None = None):
    """Khung chung của mọi thuật toán tìm kiếm.

    remember=True là tìm kiếm trên đồ thị: nhớ các trạng thái đã gặp.
    remember=False là tìm kiếm trên cây: không nhớ gì, nên dễ đi lại chỗ cũ.
    """
    started = time.perf_counter()
    plan = Plan()
    frontier.push(Node(problem.initial_state))
    seen = {problem.initial_state}

    while len(frontier) and plan.expanded < NODE_BUDGET:
        plan.max_frontier = max(plan.max_frontier, len(frontier))
        node = frontier.pop()
        plan.expanded += 1
        plan.expanded_cells.add(node.state.firefighter)

        if problem.goal_test(node.state):
            plan.found = True
            plan.cost = node.path_cost
            plan.actions, plan.cells = node.trace()
            break
        if depth_limit is not None and node.depth >= depth_limit:
            continue
        for child in problem.successors(node):
            plan.generated += 1
            if remember:
                if child.state in seen:
                    continue
                seen.add(child.state)
            frontier.push(child)

    plan.milliseconds = (time.perf_counter() - started) * 1000
    return plan


def bfs(problem: Problem) -> Plan:
    return search(problem, Fifo())


def dfs(problem: Problem) -> Plan:
    return search(problem, Lifo())


def dfs_tree(problem: Problem) -> Plan:
    return search(problem, Lifo(), remember=False, depth_limit=TREE_DEPTH_LIMIT)


def ucs(problem: Problem) -> Plan:
    return search(problem, Cheapest(lambda n: n.path_cost))


def greedy(problem: Problem, h: Heuristic) -> Plan:
    """Chỉ nhìn h: ô nào trông gần đích nhất thì mở trước. Nhanh nhưng không chắc tối ưu."""
    return search(problem, Cheapest(lambda n: h(n.state, problem)))


def astar(problem: Problem, h: Heuristic) -> Plan:
    """Nhìn cả chi phí đã đi và h: mở node có g + h nhỏ nhất."""
    return search(problem, Cheapest(lambda n: n.path_cost + h(n.state, problem)))


def h_zero(s: State, problem: Problem) -> float:
    """Không đoán gì. A* dùng nó thì thành đúng UCS."""
    return 0.0


def h_manhattan(s: State, problem: Problem) -> float:
    """Số ô tối thiểu phải đi tới đích gần nhất, bỏ qua tường và lửa.

    Không bao giờ đoán quá chi phí thật, nên A* chắc chắn ra đường rẻ nhất.
    """
    row, col = s.firefighter
    return float(min(abs(row - t[0]) + abs(col - t[1]) for t in problem.targets))


def h_fire_aware(s: State, problem: Problem) -> float:
    """Manhattan cộng thêm phạt khi đang đứng cạnh lửa.

    Có thể đoán quá chi phí thật, nên mở ít node hơn nhưng không chắc ra đường rẻ nhất.
    """
    return h_manhattan(s, problem) + DANGER * risk(s, s.firefighter)


HEURISTICS = {"không dùng": h_zero, "Manhattan": h_manhattan, "né lửa": h_fire_aware}
