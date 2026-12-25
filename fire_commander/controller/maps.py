"""Đọc bản đồ ASCII:  # tường   . sàn   W nhà gỗ   F lửa   V nạn nhân   S lính."""

from pathlib import Path

from ..model.state import State


def parse_map(text: str, max_turns: int = 100) -> State:
    rows = text.split()
    if not rows or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("Bản đồ rỗng hoặc các dòng không dài bằng nhau")

    found: dict[str, set] = {ch: set() for ch in "#.WFVS"}
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch not in found:
                raise ValueError(f"Ký tự lạ {ch!r} ở dòng {r + 1}, cột {c + 1}")
            found[ch].add((r, c))
    if len(found["S"]) != 1:
        raise ValueError("Bản đồ cần đúng một ô S")

    return State(
        height=len(rows),
        width=len(rows[0]),
        walls=frozenset(found["#"]),
        houses=frozenset(found["W"]),
        firefighter=next(iter(found["S"])),
        victims=frozenset(found["V"]),
        fire=frozenset(found["F"]),
        total_victims=len(found["V"]),
        max_turns=max_turns,
    )


def load_map(path: str | Path) -> State:
    return parse_map(Path(path).read_text(encoding="utf-8"))
