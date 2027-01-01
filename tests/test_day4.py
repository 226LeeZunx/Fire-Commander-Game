from dataclasses import replace
from pathlib import Path

import pytest

import fire_commander.controller.local_search as ls
from fire_commander.controller.fire import WINDS, RandomFire
from fire_commander.controller.maps import load_map, parse_map
from fire_commander.controller.rng import Rng
from fire_commander.controller.rules import flammable, outcome, risk
from fire_commander.controller.session import Session

MAP01 = Path(__file__).resolve().parents[1] / "data" / "map01.txt"
WIND = WINDS["thổi sang phải"]


@pytest.fixture
def level():
    return load_map(MAP01)


def test_firebreak_does_not_burn():
    s = parse_map("##### #SFW# #####")
    safe = replace(s, firebreaks=frozenset({(1, 3)}))
    assert not flammable(safe, (1, 3))
    for seed in range(30):
        assert RandomFire().step(safe, Rng(seed), None).fire == safe.fire


def test_firebreak_is_not_risky_to_stand_on():
    s = parse_map("##### #SWF# #####")
    assert risk(s, (1, 2)) == 1
    assert risk(replace(s, firebreaks=frozenset({(1, 2)})), (1, 2)) == 0


def test_candidates_are_houses_near_fire(level):
    pool = ls.candidates(level)
    assert pool and all(cell in level.houses for cell in pool)
    assert all(min(ls.distance(f, cell) for f in level.fire) <= ls.REACH for cell in pool)


def test_breaks_reduce_expected_damage(level):
    nothing = ls.damage(level, (), WIND, Rng(1))
    sealed = ls.damage(level, tuple(sorted(level.fire)[:1] and [(4, 3), (6, 3)]), WIND, Rng(1))
    assert sealed < nothing


def test_every_method_spends_the_whole_budget(level):
    for name, method in ls.METHODS.items():
        if method is None:
            continue
        plan = ls.plan_breaks(method, level, WIND, 1)
        assert len(plan.cells) == ls.BREAKS, name
        assert ls.BUDGET <= len(plan.history) <= ls.BUDGET + ls.NEIGHBOURS, name


def test_convergence_history_never_gets_worse(level):
    history = ls.plan_breaks(ls.hill_climbing, level, WIND, 1).history
    assert all(b <= a for a, b in zip(history, history[1:]))


def average(method, level, seeds=8):
    return sum(ls.plan_breaks(method, level, WIND, s).value for s in range(1, seeds + 1)) / seeds


def test_local_search_beats_random_placement(level):
    random_value = average(ls.random_search, level)
    assert average(ls.local_beam, level) < random_value
    assert average(ls.simulated_annealing, level) < random_value


def test_any_placement_beats_doing_nothing(level):
    nothing = sum(ls.damage(level, (), WIND, Rng(s)) for s in range(1, 9)) / 8
    assert average(ls.random_search, level) < nothing


def test_no_method_means_no_breaks(level):
    assert ls.plan_breaks(None, level, WIND, 1) == ls.Breaks()


def test_session_applies_the_breaks(level):
    session = Session(level, 1)
    assert session.state.firebreaks == frozenset()
    session.breaks.pick("Local beam")
    session.reset()
    assert len(session.state.firebreaks) == ls.BREAKS
    assert session.state.firebreaks <= level.houses


def test_breaks_help_the_agent_win(level):
    def wins(method):
        won = 0
        for seed in range(1, 21):
            s = Session(level, seed)
            s.agents.pick("A*")
            s.fires.pick("Lan ngẫu nhiên")
            s.winds.pick("thổi sang phải")
            s.breaks.pick(method)
            s.reset()
            won += outcome(s.play()) == "win"
        return won

    assert wins("Local beam") > wins("không dỡ nhà")


def test_breaks_button_restarts_and_explains():
    session = Session(load_map(MAP01), 1)
    session.step()
    session.next_breaks()
    assert session.state.turn == 0 and "hầm chắn lửa" in session.reason


def test_breaks_are_not_recomputed_for_unrelated_changes(level):
    session = Session(level, 1)
    session.breaks.pick("Local beam")
    session.reset()
    plan = session.break_plan
    session.next_agent()
    session.next_speed()
    assert session.break_plan is plan


def test_breaks_are_recomputed_when_the_fire_moves(level):
    session = Session(level, 1)
    session.breaks.pick("Local beam")
    session.reset()
    before = session.break_plan
    session.toggle_fire((5, 8))
    assert session.break_plan is not before
