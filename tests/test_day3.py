from pathlib import Path

import pytest

from fire_commander.controller.agents import (
    AGENTS,
    AStarAgent,
    BfsAgent,
    DfsAgent,
    DfsTreeAgent,
    GreedyAgent,
    ReflexAgent,
    SearchAgent,
    UcsAgent,
)
from fire_commander.controller.fire import WINDS
from fire_commander.controller.maps import load_map, parse_map
from fire_commander.controller.rng import Rng
from fire_commander.controller.rules import outcome, result
from fire_commander.model.action import Action
from fire_commander.controller.search import (
    astar,
    bfs,
    dfs,
    dfs_tree,
    greedy,
    h_fire_aware,
    h_manhattan,
    h_zero,
    rescue_problem,
    ucs,
)
from fire_commander.controller.session import Session

MAP01 = Path(__file__).resolve().parents[1] / "data" / "map01.txt"


@pytest.fixture
def problem():
    return rescue_problem(load_map(MAP01))


def follow(plan, state):
    """Đi theo kế hoạch từ đầu, trả về ô lính dừng lại."""
    for action in plan.actions:
        state = result(state, action)
    return state.firefighter


def test_every_algorithm_finds_a_real_path(problem):
    for solve in (bfs, dfs, ucs):
        plan = solve(problem)
        assert plan.found and follow(plan, problem.initial_state) in problem.targets


def test_heuristic_algorithms_find_a_real_path(problem):
    for solve in (greedy, astar):
        for h in (h_zero, h_manhattan, h_fire_aware):
            plan = solve(problem, h)
            assert plan.found and follow(plan, problem.initial_state) in problem.targets


def test_bfs_ucs_and_astar_agree_on_the_cheapest_cost(problem):
    best = ucs(problem).cost
    assert bfs(problem).cost == best
    assert astar(problem, h_zero).cost == best
    assert astar(problem, h_manhattan).cost == best


def test_astar_opens_fewer_nodes_than_ucs(problem):
    assert astar(problem, h_manhattan).expanded < ucs(problem).expanded


def test_astar_with_zero_heuristic_is_ucs(problem):
    assert astar(problem, h_zero).expanded == ucs(problem).expanded


def test_greedy_opens_fewest_nodes(problem):
    assert greedy(problem, h_manhattan).expanded < astar(problem, h_manhattan).expanded


def test_dfs_path_is_not_shorter_than_bfs(problem):
    assert len(dfs(problem).actions) >= len(bfs(problem).actions)


def test_tree_search_repeats_work_that_graph_search_avoids(problem):
    """Không nhớ ô đã đi nên nó quay lại chỗ cũ mãi, hết ngân sách node mà chưa ra đường."""
    tree, graph = dfs_tree(problem), dfs(problem)
    assert tree.generated > 10 * graph.generated
    assert not tree.found and graph.found


def test_manhattan_never_overestimates(problem):
    assert h_manhattan(problem.initial_state, problem) <= ucs(problem).cost


def test_fire_aware_heuristic_can_overestimate():
    """Vì đoán quá thật nên nó không bảo đảm đường rẻ nhất, đổi lại mở ít node hơn."""
    start = parse_map("##### #SWV# #.F.# #####")
    inside = result(start, Action.MOVE_RIGHT)
    problem = rescue_problem(inside)
    assert h_fire_aware(inside, problem) > ucs(problem).cost
    assert h_manhattan(inside, problem) <= ucs(problem).cost


def test_agent_replans_when_fire_blocks_the_plan():
    s = parse_map("##### #S..# #WWV# #####")
    agent = BfsAgent(Rng(1))
    agent.act(s)
    assert agent.replans == 1
    blocked = s.__class__(**{**s.__dict__, "fire": frozenset(agent.plan.cells[:1] + [(1, 2)])})
    agent.act(blocked)
    assert agent.replans == 2


def test_agent_sprays_when_there_is_no_path():
    """Lính ở giữa tường, lối duy nhất tới nạn nhân đang cháy."""
    s = parse_map("##### #SFV# #####")
    action, reason = BfsAgent(Rng(1)).act(s)
    assert action.kind == "spray" and "phun nước" in reason


def test_agent_does_not_search_again_while_nothing_changed():
    s = parse_map("##### #SFV# #####")
    agent = BfsAgent(Rng(1))
    agent.act(s)
    agent.act(s)
    assert agent.replans == 1


def test_agent_records_nodes_and_plans():
    session = Session(load_map(MAP01), 1)
    session.agents.pick(AStarAgent.name)
    session.reset()
    session.play()
    assert session.agent.replans >= 1 and session.agent.total_expanded > 0


def wins(agent_class, fire="Lan ngẫu nhiên", seeds=20):
    won = 0
    for seed in range(1, seeds + 1):
        session = Session(load_map(MAP01), seed)
        session.agents.pick(agent_class.name)
        session.fires.pick(fire)
        session.winds.pick("thổi sang phải")
        session.reset()
        won += outcome(session.play()) == "win"
    return won


@pytest.mark.parametrize("agent_class", [BfsAgent, UcsAgent, AStarAgent, GreedyAgent])
def test_search_agents_beat_reflex(agent_class):
    assert wins(agent_class) > wins(ReflexAgent)


def test_tree_search_agent_is_the_weakest():
    assert wins(DfsTreeAgent) < wins(AStarAgent)


def test_every_agent_can_be_selected():
    session = Session(load_map(MAP01), 1)
    for agent in AGENTS:
        session.agents.pick(agent.name)
        session.reset()
        assert session.agent.name and session.agent.idea
        assert session.step()


def test_search_agents_use_the_chosen_heuristic():
    session = Session(load_map(MAP01), 1)
    session.agents.pick(GreedyAgent.name)
    names = []
    for _ in range(3):
        session.reset()
        names.append(session.heuristics.name)
        assert session.agent.heuristic is not None
        session.next_heuristic()
    assert len(set(names)) == 3


def test_search_agent_base_class_needs_an_algorithm():
    with pytest.raises(NotImplementedError):
        SearchAgent(Rng(1)).act(load_map(MAP01))


def test_dfs_agent_is_slower_than_astar_but_still_wins():
    assert wins(DfsAgent, fire="Đứng yên") > 0


def test_changing_an_option_restarts_and_says_why():
    session = Session(load_map(MAP01), 1)
    session.step()
    session.next_fire()
    assert session.state.turn == 0
    assert "Đã đổi phe lửa" in session.reason and "chạy lại" in session.reason


def test_seed_button_never_crashes_on_an_unlisted_seed():
    session = Session(load_map(MAP01), 7)
    seeds = set()
    for _ in range(12):
        session.next_seed()
        seeds.add(session.seed)
    assert seeds == {1, 2, 3, 4, 5}


def test_risky_steps_counts_steps_not_turns():
    """Đứng yên phun nước cạnh lửa không phải một bước liều mới."""
    s = parse_map("##### #SWV# #.F.# #####")
    session = Session(s, 1)
    session.state = result(s, Action.MOVE_RIGHT)
    session.risky_steps = 1
    before = session.risky_steps
    session.agent = type("Đứng", (), {"name": "x", "idea": "", "act": lambda self, st: (Action.WAIT, "")})()
    session.step()
    assert session.risky_steps == before


def test_speed_button_does_not_restart_the_game():
    session = Session(load_map(MAP01), 1)
    session.step()
    turn = session.state.turn
    session.next_speed()
    assert session.state.turn == turn
