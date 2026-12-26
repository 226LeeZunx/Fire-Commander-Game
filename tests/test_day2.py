from dataclasses import replace
from pathlib import Path

import pytest

from fire_commander.controller.fire import (
    FIRES,
    STEADY_EVERY,
    WINDS,
    RandomFire,
    StaticFire,
    SteadyFire,
)
from fire_commander.controller.maps import load_map, parse_map
from fire_commander.controller.rng import Rng
from fire_commander.controller.rules import outcome
from fire_commander.controller.session import Session

MAP01 = Path(__file__).resolve().parents[1] / "data" / "map01.txt"


def play(fire_index=0, wind="không gió", seed=1, agent_index=0):
    session = Session(load_map(MAP01), seed)
    session.fire_index = fire_index
    session.wind_index = list(WINDS).index(wind)
    session.agent_index = agent_index
    session.reset()
    return session


def test_static_fire_never_spreads():
    s = parse_map("##### #SFW# #####")
    assert StaticFire().step(s, Rng(1), None) == s


def test_fire_burns_houses_but_not_road():
    s = replace(parse_map("##### #SFW# #####"), turn=STEADY_EVERY)
    after = SteadyFire().step(s, Rng(1), None)
    assert (1, 3) in after.fire
    assert (1, 1) not in after.fire


def test_steady_fire_spreads_on_schedule():
    s = parse_map("##### #SFW# #####")
    for turn in range(1, STEADY_EVERY):
        assert SteadyFire().step(replace(s, turn=turn), Rng(1), None).fire == s.fire
    assert len(SteadyFire().step(replace(s, turn=STEADY_EVERY), Rng(1), None).fire) == 2


def test_wind_blocks_spread_upwind():
    s = replace(parse_map("###### #WFWS# ######"), turn=STEADY_EVERY)
    after = SteadyFire().step(s, Rng(1), WINDS["thổi sang phải"])
    assert (1, 3) in after.fire and (1, 1) not in after.fire


def test_wind_makes_random_fire_faster_downwind():
    s = parse_map("##### #SFW# #####")
    def turns_to_catch(wind, seed):
        after, n = s, 0
        while (1, 3) not in after.fire:
            after = RandomFire().step(after, Rng(seed + n), WINDS[wind])
            n += 1
        return n
    downwind = sum(turns_to_catch("thổi sang phải", k) for k in range(40))
    upwind = sum(turns_to_catch("thổi sang trái", k) for k in range(40))
    assert downwind < upwind


def test_fire_reaching_victim_loses():
    s = parse_map("##### #SFV# #####")
    after, seed = s, 0
    while (1, 3) not in after.fire:
        after = RandomFire().step(after, Rng(seed := seed + 1), None)
    assert outcome(after) == "lose"


@pytest.mark.parametrize("fire_index", range(len(FIRES)))
def test_same_seed_same_game(fire_index):
    first = play(fire_index, "thổi sang phải", seed=3).play()
    again = play(fire_index, "thổi sang phải", seed=3).play()
    assert (first.turn, first.fire, first.victims) == (again.turn, again.fire, again.victims)


def test_different_seeds_give_different_games():
    assert len({play(2, "thổi sang phải", seed).play().turn for seed in range(1, 20)}) > 1


@pytest.mark.parametrize("fire_index", range(len(FIRES)))
def test_headless_game_always_ends(fire_index):
    s = play(fire_index, "thổi sang phải", seed=5).play()
    assert outcome(s) in ("win", "lose") and s.turn <= s.max_turns


def wins(agent_index, fire_index, wind="thổi sang phải"):
    return sum(
        outcome(play(fire_index, wind, seed, agent_index).play()) == "win"
        for seed in range(1, 31)
    )


def test_reflex_beats_random_agent():
    assert wins(0, 0) > wins(1, 0)


def test_spreading_fire_is_harder_than_static():
    assert wins(0, 0) >= wins(0, 1) and wins(0, 0) >= wins(0, 2)
