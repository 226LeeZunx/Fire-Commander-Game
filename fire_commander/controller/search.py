"""Problem và Node theo khuôn môn học. BFS, DFS, A*... sẽ viết ở đây (ngày 3)."""

from collections.abc import Callable
from dataclasses import dataclass

from ..model.action import Action
from ..model.state import State
from .rules import legal_actions, result


@dataclass(frozen=True)
class Node:
    state: State
    parent: "Node | None" = None
    action: Action | None = None
    path_cost: int = 0

    def path(self) -> list[Action]:
        """Dãy hành động từ gốc tới node này."""
        if self.parent is None:
            return []
        return [*self.parent.path(), self.action]


@dataclass(frozen=True)
class Problem:
    initial_state: State
    goal_test: Callable[[State], bool]

    def successors(self, node: Node) -> list[Node]:
        return [
            Node(result(node.state, a), node, a, node.path_cost + 1)
            for a in legal_actions(node.state)
            if a.kind != "wait"
        ]
