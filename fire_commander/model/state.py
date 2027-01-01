"""Ảnh chụp toàn bộ ván chơi tại một lượt. Mỗi ô là cặp (hàng, cột)."""

from dataclasses import dataclass, field

Cell = tuple[int, int]


@dataclass(frozen=True)
class State:
    """Bất biến và hashable, để thuật toán thử nước đi mà không làm hỏng game thật.

    victims chỉ gồm nạn nhân chưa được cứu.
    firebreaks là những căn nhà đã dỡ đi, đi qua được nhưng không cháy được.
    turn không được tính khi so sánh hai State.
    """

    height: int
    width: int
    walls: frozenset[Cell]
    houses: frozenset[Cell]
    firefighter: Cell
    victims: frozenset[Cell]
    fire: frozenset[Cell]
    total_victims: int
    firebreaks: frozenset[Cell] = frozenset()
    max_turns: int = 100
    turn: int = field(default=0, compare=False)
