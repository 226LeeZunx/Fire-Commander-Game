"""Chạy nhiều ván không giao diện và ghi kết quả ra thư mục results/.

    python run_experiments.py [số_seed]
"""

import csv
import sys
from pathlib import Path

from fire_commander.controller.agents import AGENTS, AStarAgent, GreedyAgent
from fire_commander.controller.fire import FIRES
from fire_commander.controller.local_search import METHODS, plan_breaks
from fire_commander.controller.maps import load_map
from fire_commander.controller.rules import outcome, rescued, score
from fire_commander.controller.search import HEURISTICS
from fire_commander.controller.session import Session

ROOT = Path(__file__).resolve().parent
WIND = "thổi sang phải"
SPREADING = "Lan ngẫu nhiên"
NO_BREAKS = "không dỡ nhà"
COLUMNS = [
    "agent", "heuristic", "fire", "breaks", "wind", "seed",
    "outcome", "turns", "rescued", "score", "replans", "expanded", "risky_steps",
]


def one_game(level, agent, fire, heuristic, breaks, seed):
    session = Session(level, seed)
    session.agents.pick(agent)
    session.fires.pick(fire)
    session.heuristics.pick(heuristic)
    session.breaks.pick(breaks)
    session.winds.pick(WIND)
    session.reset()
    s = session.play()
    return {
        "agent": agent,
        "heuristic": heuristic,
        "fire": fire,
        "breaks": breaks,
        "wind": WIND,
        "seed": seed,
        "outcome": outcome(s),
        "turns": s.turn,
        "rescued": rescued(s),
        "score": score(s),
        "replans": getattr(session.agent, "replans", 0),
        "expanded": getattr(session.agent, "total_expanded", 0),
        "risky_steps": session.risky_steps,
    }


def run(level, seeds):
    rows = [
        one_game(level, agent.name, fire.name, "Manhattan", NO_BREAKS, seed)
        for agent in AGENTS
        for fire in FIRES
        for seed in range(1, seeds + 1)
    ]
    rows += [
        one_game(level, agent.name, SPREADING, heuristic, NO_BREAKS, seed)
        for agent in (GreedyAgent, AStarAgent)
        for heuristic in HEURISTICS
        for seed in range(1, seeds + 1)
        if heuristic != "Manhattan"
    ]
    rows += [
        one_game(level, AStarAgent.name, SPREADING, "Manhattan", breaks, seed)
        for breaks in METHODS
        for seed in range(1, seeds + 1)
        if breaks != NO_BREAKS
    ]
    return rows


def table(title, rows, key, first_column):
    print(f"\n{title}")
    head = f"{'Thắng':>8}{'Lượt TB':>10}{'Điểm TB':>10}{'Node mở TB':>13}{'Bước liều TB':>15}"
    print(f"{first_column:<22}{head}")
    groups = {}
    for row in rows:
        groups.setdefault(key(row), []).append(row)
    for name, group in groups.items():
        wins = [r for r in group if r["outcome"] == "win"]
        turns = sum(r["turns"] for r in wins) / len(wins) if wins else 0
        nodes = sum(r["expanded"] for r in group) / len(group)
        points = sum(r["score"] for r in group) / len(group)
        risky = sum(r["risky_steps"] for r in group) / len(group)
        rate = f"{len(wins)}/{len(group)}"
        print(f"{name:<22}{rate:>8}{turns:>10.1f}{points:>10.1f}{nodes:>13.0f}{risky:>15.1f}")


def convergence(level, seeds):
    """Đường hội tụ của từng thuật toán tìm kiếm cục bộ, trung bình trên nhiều seed."""
    from fire_commander.controller.fire import WINDS

    rows, summary = [], {}
    for name, method in METHODS.items():
        if method is None:
            continue
        curves = [plan_breaks(method, level, WINDS[WIND], seed).history for seed in range(1, seeds + 1)]
        length = min(len(c) for c in curves)
        average = [sum(c[i] for c in curves) / len(curves) for i in range(length)]
        summary[name] = average
        rows += [{"method": name, "step": i + 1, "best": round(v, 2)} for i, v in enumerate(average)]
    return rows, summary


def main() -> None:
    seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    level = load_map(ROOT / "data" / "map01.txt")
    out = ROOT / "results"
    out.mkdir(exist_ok=True)

    rows = run(level, seeds)
    with (out / "ket_qua.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    plain = [r for r in rows if r["heuristic"] == "Manhattan" and r["breaks"] == NO_BREAKS]
    table(
        "C1 - lửa đứng yên: tìm đường tới nạn nhân",
        [r for r in plain if r["fire"] == FIRES[0].name],
        lambda r: r["agent"],
        "Phe lính",
    )
    table(
        f"C2 - lửa {SPREADING.lower()}, gió {WIND}: vừa tránh lửa vừa đi nhanh",
        [r for r in plain if r["fire"] == SPREADING],
        lambda r: r["agent"],
        "Phe lính",
    )
    for agent in ("Greedy", "A*"):
        table(
            f"{agent} với 3 heuristic (lửa {SPREADING.lower()})",
            [r for r in rows if r["agent"] == agent and r["fire"] == SPREADING
             and r["breaks"] == NO_BREAKS],
            lambda r: r["heuristic"],
            "Heuristic",
        )
    table(
        f"C3 - dỡ nhà làm hầm chắn lửa trước khi chạy (A*, lửa {SPREADING.lower()})",
        [r for r in rows if r["agent"] == "A*" and r["fire"] == SPREADING
         and r["heuristic"] == "Manhattan"],
        lambda r: r["breaks"],
        "Cách chọn hầm",
    )

    curve_rows, summary = convergence(level, min(seeds, 10))
    with (out / "hoi_tu.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, ["method", "step", "best"])
        writer.writeheader()
        writer.writerows(curve_rows)
    print("\nĐường hội tụ (thiệt hại ước tính, càng nhỏ càng tốt)")
    print(f"{'Thuật toán':<22}{'lần 1':>8}{'lần 20':>9}{'lần 40':>9}{'lần 80':>9}")
    for name, curve in summary.items():
        marks = [curve[min(i, len(curve) - 1)] for i in (0, 19, 39, 79)]
        print(f"{name:<22}" + "".join(f"{m:>9.1f}" for m in marks))

    print(f"\nĐã ghi {len(rows)} ván vào results/ket_qua.csv và đường hội tụ vào results/hoi_tu.csv")


if __name__ == "__main__":
    main()
