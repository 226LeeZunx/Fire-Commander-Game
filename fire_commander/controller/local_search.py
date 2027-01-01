"""Chương 4: tìm kiếm cục bộ. Chọn vài căn nhà để dỡ làm hầm chắn lửa.

Khác chương 3 ở chỗ không có đường đi nào cả. Ta có sẵn một phương án và một
hàm chấm điểm, rồi sửa dần phương án cho điểm tốt hơn.

Chấm điểm bằng Monte Carlo: thả cho lửa cháy tự do vài lần rồi lấy trung bình
thiệt hại. Điểm càng nhỏ càng tốt.
"""

import math
from dataclasses import dataclass, replace

from ..model.state import Cell, State
from .fire import RandomFire
from .rng import Rng

BREAKS = 4
REACH = 6
SAMPLES = 6
HORIZON = 40
VICTIM_WEIGHT = 50
BUDGET = 80
NEIGHBOURS = 6
RESTART_AFTER = 12
BEAM_WIDTH = 3
START_TEMPERATURE = 8.0

FREE_FIRE = RandomFire()


def distance(a: Cell, b: Cell) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def candidates(level: State) -> list[Cell]:
    """Chỉ xét nhà gỗ gần lửa. Dỡ nhà ở xa thì chẳng để làm gì."""
    near = {
        cell
        for cell in level.houses
        for f in level.fire
        if distance(f, cell) <= REACH
    }
    return sorted(near)


def damage(level: State, cells: tuple[Cell, ...], wind, rng: Rng) -> float:
    """Thả lửa cháy tự do SAMPLES lần, lấy trung bình số ô cháy và nạn nhân mất."""
    start = replace(level, firebreaks=frozenset(cells))
    total = 0.0
    for _ in range(SAMPLES):
        s = start
        for _ in range(HORIZON):
            s = FREE_FIRE.step(s, rng, wind)
        total += len(s.fire) + VICTIM_WEIGHT * len(s.fire & s.victims)
    return total / SAMPLES


class Scorer:
    """Chấm điểm và ghi lại đường hội tụ, để so sánh các thuật toán công bằng.

    Mọi thuật toán được dùng đúng BUDGET lần chấm điểm.
    """

    def __init__(self, level: State, wind, rng: Rng) -> None:
        self.level = level
        self.wind = wind
        self.rng = rng
        self.best = math.inf
        self.history: list[float] = []

    @property
    def spent(self) -> bool:
        return len(self.history) >= BUDGET

    def __call__(self, cells: tuple[Cell, ...]) -> float:
        value = damage(self.level, cells, self.wind, self.rng)
        self.best = min(self.best, value)
        self.history.append(self.best)
        return value


def random_cells(pool: list[Cell], rng: Rng) -> tuple[Cell, ...]:
    return tuple(rng.sample(pool, min(BREAKS, len(pool))))


def neighbours(cells: tuple[Cell, ...], pool: list[Cell], rng: Rng, count: int):
    """Hàng xóm của một phương án: đổi đúng một ô đã chọn sang ô khác."""
    out = []
    for _ in range(count):
        i = rng.choice(range(len(cells)))
        other = rng.choice(pool)
        if other not in cells:
            out.append(cells[:i] + (other,) + cells[i + 1 :])
    return out


def random_search(score: Scorer, pool: list[Cell], rng: Rng):
    """Mốc so sánh: cứ bốc bừa, không sửa gì cả."""
    best, best_value = None, math.inf
    while not score.spent:
        cells = random_cells(pool, rng)
        value = score(cells)
        if value < best_value:
            best, best_value = cells, value
    return best, best_value


def hill_climbing(score: Scorer, pool: list[Cell], rng: Rng):
    """Leo đồi: mỗi bước thử vài hàng xóm, đi sang cái tốt nhất.

    Không hàng xóm nào tốt hơn là đã lên tới đỉnh. Đỉnh đó có thể chỉ là đỉnh
    địa phương, nên hết đà thì nhảy sang chỗ khác leo lại.
    """
    best, best_value = None, math.inf
    while not score.spent:
        cells = random_cells(pool, rng)
        value = score(cells)
        for _ in range(RESTART_AFTER):
            if score.spent:
                break
            options = [(score(n), n) for n in neighbours(cells, pool, rng, NEIGHBOURS)]
            if not options or min(options)[0] >= value:
                break
            value, cells = min(options)
        if value < best_value:
            best, best_value = cells, value
    return best, best_value


def local_beam(score: Scorer, pool: list[Cell], rng: Rng):
    """Giữ cùng lúc BEAM_WIDTH phương án tốt nhất thay vì một."""
    beams = [(score(c), c) for c in (random_cells(pool, rng) for _ in range(BEAM_WIDTH))]
    while not score.spent:
        children = []
        for _, cells in beams:
            for n in neighbours(cells, pool, rng, NEIGHBOURS // BEAM_WIDTH + 1):
                if score.spent:
                    break
                children.append((score(n), n))
        beams = sorted(beams + children)[:BEAM_WIDTH]
    best_value, best = min(beams)
    return best, best_value


def simulated_annealing(score: Scorer, pool: list[Cell], rng: Rng):
    """Luyện kim: lúc còn nóng thì chịu đi cả nước xấu để thoát đỉnh địa phương.

    Càng về sau nhiệt độ càng giảm, nước xấu càng khó được nhận.
    """
    cells = random_cells(pool, rng)
    value = score(cells)
    best, best_value = cells, value
    while not score.spent:
        temperature = START_TEMPERATURE * (1 - len(score.history) / BUDGET)
        options = neighbours(cells, pool, rng, 1)
        if not options:
            continue
        candidate = options[0]
        new_value = score(candidate)
        better = value - new_value
        if better > 0 or (temperature > 0 and rng.random() < math.exp(better / temperature)):
            cells, value = candidate, new_value
        if value < best_value:
            best, best_value = cells, value
    return best, best_value


@dataclass(frozen=True)
class Breaks:
    """Kết quả một lần tìm kiếm cục bộ."""

    cells: frozenset[Cell] = frozenset()
    value: float = 0.0
    history: tuple[float, ...] = ()


def plan_breaks(method, level: State, wind, seed: int) -> Breaks:
    """Chạy một thuật toán tìm kiếm cục bộ trên màn đang chơi."""
    pool = candidates(level)
    if method is None or len(pool) < BREAKS:
        return Breaks()
    rng = Rng(seed + 500)
    score = Scorer(level, wind, rng)
    cells, value = method(score, pool, rng)
    return Breaks(frozenset(cells or ()), value, tuple(score.history))


METHODS = {
    "không dỡ nhà": None,
    "Đặt ngẫu nhiên": random_search,
    "Hill-climbing": hill_climbing,
    "Local beam": local_beam,
    "Simulated annealing": simulated_annealing,
}
