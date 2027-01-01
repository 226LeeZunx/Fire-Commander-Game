"""Phe lửa: mỗi lượt quyết định những ô nào bắt lửa.

Ô cháy được là nhà gỗ hoặc ô đang có nạn nhân, trừ ô đã dỡ làm hầm chắn lửa.
Lính đứng trên nhà gỗ cũng có thể bị lửa bắt. Lửa chạm người là thua, luật đó
nằm ở rules.outcome.
"""

from dataclasses import replace

from ..model.state import Cell, State
from .rng import Rng
from .rules import flammable, neighbors

WINDS = {
    "không gió": None,
    "thổi lên": (-1, 0),
    "thổi xuống": (1, 0),
    "thổi sang trái": (0, -1),
    "thổi sang phải": (0, 1),
}

STEADY_EVERY = 5
CHANCE = {"xuôi gió": 0.18, "ngang gió": 0.08, "ngược gió": 0.02}


def burnable(s: State, cell: Cell) -> bool:
    return cell not in s.fire and flammable(s, cell)


def pairs(s: State) -> list[tuple[Cell, Cell]]:
    """Các cặp (ô đang cháy, ô kề bên có thể bắt lửa)."""
    return [(b, n) for b in sorted(s.fire) for n in neighbors(b) if burnable(s, n)]


def wind_side(burning: Cell, catching: Cell, wind: Cell | None) -> str:
    """Ô sắp cháy nằm xuôi gió, ngược gió hay ngang gió so với ô đang cháy."""
    if wind is None:
        return "ngang gió"
    step = (catching[0] - burning[0], catching[1] - burning[1])
    if step == wind:
        return "xuôi gió"
    if step == (-wind[0], -wind[1]):
        return "ngược gió"
    return "ngang gió"


class StaticFire:
    name = "Đứng yên"
    idea = "Lửa không lan. Dùng khi chỉ muốn xem lính tìm đường."

    def step(self, s: State, rng: Rng, wind: Cell | None) -> State:
        return s


class SteadyFire:
    name = "Lan đều"
    idea = (
        f"Cứ {STEADY_EVERY} lượt, mọi ô cháy được cạnh lửa đều bắt lửa, "
        "trừ ô nằm ngược gió. Không có may rủi."
    )

    def step(self, s: State, rng: Rng, wind: Cell | None) -> State:
        if s.turn == 0 or s.turn % STEADY_EVERY:
            return s
        caught = {n for b, n in pairs(s) if wind_side(b, n, wind) != "ngược gió"}
        return replace(s, fire=s.fire | caught)


class RandomFire:
    name = "Lan ngẫu nhiên"
    idea = (
        f"Mỗi lượt, ô cháy được cạnh lửa bắt lửa với xác suất {CHANCE['ngang gió']:.0%}, "
        f"xuôi gió {CHANCE['xuôi gió']:.0%}, ngược gió {CHANCE['ngược gió']:.0%}."
    )

    def step(self, s: State, rng: Rng, wind: Cell | None) -> State:
        caught = {n for b, n in pairs(s) if rng.random() < CHANCE[wind_side(b, n, wind)]}
        return replace(s, fire=s.fire | caught)


FIRES = [StaticFire, SteadyFire, RandomFire]
