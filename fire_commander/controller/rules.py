"""Luật chơi (mô tả bằng lời ở docs/LUAT_CHOI.md). Toàn hàm thuần: không sửa state cũ."""

from dataclasses import replace

from ..model.action import Action
from ..model.state import Cell, State


def target(cell: Cell, a: Action) -> Cell:
    """Ô mà hành động tác động tới."""
    return cell[0] + a.offset[0], cell[1] + a.offset[1]


def neighbors(cell: Cell) -> list[Cell]:
    """Bốn ô kề bên, chưa kiểm tra có nằm trong bản đồ không."""
    row, col = cell
    return [(row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)]


def is_floor(s: State, cell: Cell) -> bool:
    row, col = cell
    return 0 <= row < s.height and 0 <= col < s.width and cell not in s.walls


def legal_actions(s: State) -> list[Action]:
    actions = []
    for a in Action:
        t = target(s.firefighter, a)
        if a.kind == "move" and is_floor(s, t) and t not in s.fire:
            actions.append(a)
        elif a.kind == "spray" and t in s.fire:
            actions.append(a)
        elif a.kind == "wait":
            actions.append(a)
    return actions


def result(s: State, a: Action) -> State:
    """Trạng thái mới sau khi làm hành động a."""
    if a not in legal_actions(s):
        raise ValueError(f"Hành động không hợp lệ: {a.name}")
    t = target(s.firefighter, a)
    if a.kind == "move":
        return replace(s, firefighter=t, victims=s.victims - {t}, turn=s.turn + 1)
    if a.kind == "spray":
        return replace(s, fire=s.fire - {t}, turn=s.turn + 1)
    return replace(s, turn=s.turn + 1)


def flammable(s: State, cell: Cell) -> bool:
    """Nhà gỗ và ô có nạn nhân thì cháy được. Đường, tường và hầm chắn lửa thì không."""
    if cell in s.firebreaks:
        return False
    return cell in s.houses or cell in s.victims


def risk(s: State, cell: Cell) -> int:
    """Số ngọn lửa kề một ô cháy được. Đứng ở ô như vậy là liều: lửa có thể bắt sang."""
    if not flammable(s, cell):
        return 0
    return sum(1 for n in neighbors(cell) if n in s.fire)


def rescued(s: State) -> int:
    return s.total_victims - len(s.victims)


def outcome(s: State) -> str:
    """'win', 'lose' hoặc 'playing'."""
    if s.fire & s.victims or s.firefighter in s.fire:
        return "lose"
    if not s.victims:
        return "win"
    return "lose" if s.turn >= s.max_turns else "playing"


def score(s: State) -> int:
    """Cứu 1 người +50, mỗi lượt -1, mỗi ô đang cháy -2."""
    return 50 * rescued(s) - s.turn - 2 * len(s.fire)
