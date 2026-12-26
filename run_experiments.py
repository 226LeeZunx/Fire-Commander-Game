"""Chạy nhiều ván không giao diện và ghi kết quả ra results/day2.csv.

    python run_experiments.py [số_seed]
"""

import csv
import sys
from pathlib import Path

from fire_commander.controller.fire import FIRES, WINDS
from fire_commander.controller.maps import load_map
from fire_commander.controller.rules import outcome, rescued, score
from fire_commander.controller.session import Session

ROOT = Path(__file__).resolve().parent
COLUMNS = ["agent", "fire", "wind", "seed", "outcome", "turns", "rescued", "score"]


def one_game(level, agent_index, fire_index, wind_index, seed):
    session = Session(level, seed)
    session.agent_index, session.fire_index, session.wind_index = (
        agent_index,
        fire_index,
        wind_index,
    )
    session.reset()
    s = session.play()
    return {
        "agent": session.agent.name,
        "fire": session.fire.name,
        "wind": session.wind_name,
        "seed": seed,
        "outcome": outcome(s),
        "turns": s.turn,
        "rescued": rescued(s),
        "score": score(s),
    }


def run(seeds):
    from fire_commander.controller.agents import AGENTS

    level = load_map(ROOT / "data" / "map01.txt")
    wind_index = list(WINDS).index("thổi sang phải")
    return [
        one_game(level, a, f, wind_index, seed)
        for a in range(len(AGENTS))
        for f in range(len(FIRES))
        for seed in range(1, seeds + 1)
    ]


def summarize(rows):
    groups = {}
    for row in rows:
        groups.setdefault((row["agent"], row["fire"]), []).append(row)
    print(f"{'Phe lính':<12}{'Phe lửa':<16}{'Thắng':>8}{'Lượt TB':>10}{'Điểm TB':>10}")
    for (agent, fire), group in groups.items():
        wins = [r for r in group if r["outcome"] == "win"]
        turns = sum(r["turns"] for r in wins) / len(wins) if wins else 0
        points = sum(r["score"] for r in group) / len(group)
        rate = f"{len(wins)}/{len(group)}"
        print(f"{agent:<12}{fire:<16}{rate:>8}{turns:>10.1f}{points:>10.1f}")


def main() -> None:
    seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    rows = run(seeds)
    out = ROOT / "results" / "day2.csv"
    out.parent.mkdir(exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    summarize(rows)
    print(f"\nĐã ghi {len(rows)} ván vào {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
