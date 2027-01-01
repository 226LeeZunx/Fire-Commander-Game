import ast
from pathlib import Path

import pytest

from fire_commander.controller.maps import load_map, parse_map
from fire_commander.controller.rules import legal_actions, outcome, result
from fire_commander.controller.search import Node, Problem
from fire_commander.controller.session import Session
from fire_commander.model.action import Action

ROOT = Path(__file__).resolve().parents[1]
MAP01 = ROOT / "data" / "map01.txt"


def run(session):
    while session.step():
        pass
    return outcome(session.state), session.state.turn


def test_rules():
    s = parse_map("#### #SF# #V.# ####")
    assert Action.MOVE_UP not in legal_actions(s)
    assert Action.MOVE_RIGHT not in legal_actions(s)
    sprayed = result(s, Action.SPRAY_RIGHT)
    assert Action.MOVE_RIGHT in legal_actions(sprayed) and s.fire
    assert outcome(result(s, Action.MOVE_DOWN)) == "win"
    with pytest.raises(ValueError):
        result(s, Action.MOVE_UP)


def test_turn_limit():
    assert outcome(result(parse_map("S.V", max_turns=1), Action.WAIT)) == "lose"


@pytest.mark.parametrize("text", ["", "S. .", "S?", "..", "SS"])
def test_bad_map(text):
    with pytest.raises(ValueError):
        parse_map(text)


def test_place_fire_only_before_start():
    session = Session(load_map(MAP01))
    assert session.toggle_fire((1, 3)) and (1, 3) in session.state.fire
    assert session.toggle_fire((1, 3)) and (1, 3) not in session.state.fire
    assert not session.toggle_fire((0, 0))
    assert not session.toggle_fire(session.state.firefighter)
    session.step()
    assert not session.toggle_fire((1, 4))


def test_same_seed_same_game():
    session = Session(load_map(MAP01), seed=7)
    first = run(session)
    session.reset()
    assert run(session) == first


def test_search_problem():
    start = load_map(MAP01)
    problem = Problem(start, start.victims)
    children = problem.successors(Node(start))
    assert children
    for child in children:
        actions, cells = child.trace()
        assert len(actions) == 1 and cells[0] == start.firefighter
    assert not problem.goal_test(start)


def test_buttons_and_mouse(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    from fire_commander.view.app import App
    from fire_commander.view.painter import CELL

    app = App(Session(load_map(MAP01)))
    app.click((3 * CELL + 1, CELL + 1))
    assert (1, 3) in app.session.state.fire
    app.click(app.buttons["run"].center)
    app.session.tick()
    assert app.session.state.turn == 1
    app.click(app.buttons["agent"].center)
    assert app.session.state.turn == 0 and app.session.agent.name == "Ngẫu nhiên"
    app.draw()


@pytest.mark.parametrize(
    "layer, forbidden",
    [("model", ["controller", "view", "pygame"]), ("controller", ["view", "pygame"])],
)
def test_layers_only_depend_downwards(layer, forbidden):
    for file in (ROOT / "fire_commander" / layer).glob("*.py"):
        for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            else:
                continue
            for name in names:
                assert not set(name.split(".")) & set(forbidden), f"{file.name} import {name}"
