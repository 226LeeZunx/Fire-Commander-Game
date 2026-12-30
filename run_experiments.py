"""Chạy nhiều ván không giao diện và ghi kết quả ra results/ket_qua.csv.

    python run_experiments.py [số_seed]
"""

import csv
import sys
from pathlib import Path

from fire_commander.controller.agents import AGENTS, AStarAgent, GreedyAgent
from fire_commander.controller.fire import FIRES, WINDS
from fire_commander.controller.maps import load_map
from fire_commander.controller.rules import outcome, rescued, score
from fire_commander.controller.search import HEURISTICS
from fire_commander.controller.session import Session

ROOT = Path(__file__).resolve().parent
WIND = "thổi sang phải"
COLUMNS = [
    "agent", "heuristic", "fire", "wind", "seed",
    "outcome", "turns", "rescued", "score", "replans", "expanded", "risky_steps",
]


def one_game(level, agent_index, fire_index, heuristic_index, seed):
    session = Session(level, seed)
    session.agent_index = agent_index
    session.fire_index = fire_index
    session.heuristic_index = heuristic_index
    session.wind_index = list(WINDS).index(WIND)
    session.reset()
    s = session.play()
    return {
        "agent": session.agent.name,
        "heuristic": session.heuristic_name,
        "fire": session.fire.name,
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


def run(seeds):
    level = load_map(ROOT / "data" / "map01.txt")
    manhattan = list(HEURISTICS).index("Manhattan")
    rows = [
        one_game(level, agent, fire, manhattan, seed)
        for agent in range(len(AGENTS))
        for fire in range(len(FIRES))
        for seed in range(1, seeds + 1)
    ]
    rows += [
        one_game(level, AGENTS.index(agent), 2, heuristic, seed)
        for agent in (GreedyAgent, AStarAgent)
        for heuristic in range(len(HEURISTICS))
        for seed in range(1, seeds + 1)
        if heuristic != manhattan
    ]
    return rows


def table(title, rows, key, first_column):
    print(f"\n{title}")
    head = f"{'Thắng':>8}{'Lượt TB':>10}{'Điểm TB':>10}{'Node mở TB':>13}{'Bước liều TB':>15}"
    print(f"{first_column:<16}{head}")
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
        print(f"{name:<16}{rate:>8}{turns:>10.1f}{points:>10.1f}{nodes:>13.0f}{risky:>15.1f}")


def main() -> None:
    seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    rows = run(seeds)
    out = ROOT / "results" / "ket_qua.csv"
    out.parent.mkdir(exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    static, spreading = FIRES[0].name, FIRES[2].name
    table(
        f"C1 - lửa {static.lower()}: tìm đường tới nạn nhân",
        [r for r in rows if r["fire"] == static and r["heuristic"] == "Manhattan"],
        lambda r: r["agent"],
        "Phe lính",
    )
    table(
        f"C2 - lửa {spreading.lower()}, gió {WIND}: vừa tránh lửa vừa đi nhanh",
        [r for r in rows if r["fire"] == spreading and r["heuristic"] == "Manhattan"],
        lambda r: r["agent"],
        "Phe lính",
    )
    for agent in ("Greedy", "A*"):
        table(
            f"{agent} với 3 heuristic (lửa {spreading.lower()})",
            [r for r in rows if r["agent"] == agent and r["fire"] == spreading],
            lambda r: r["heuristic"],
            "Heuristic",
        )
    print(f"\nĐã ghi {len(rows)} ván vào {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
