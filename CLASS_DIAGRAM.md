# Class diagram

Chỉ vẽ những gì **đã có trong code**. Phần sẽ thêm nằm ở bảng cuối.
Hộp ghi `module` là file chứa các hàm, không phải class.

## Model: thực thể trong game

```mermaid
classDiagram
    class State {
        <<frozen>>
        +height: int
        +width: int
        +walls: frozenset
        +houses: frozenset
        +firefighter: Cell
        +victims: frozenset
        +fire: frozenset
        +total_victims: int
        +max_turns: int
        +turn: int
    }
    class Action {
        <<enumeration>>
        MOVE_UP
        MOVE_DOWN
        MOVE_LEFT
        MOVE_RIGHT
        SPRAY_UP
        SPRAY_DOWN
        SPRAY_LEFT
        SPRAY_RIGHT
        WAIT
        +kind
        +offset
    }
```

`Cell` là cặp (hàng, cột).

## Controller: vận hành một ván

```mermaid
classDiagram
    direction LR
    class Session {
        +level: State
        +state: State
        +agent
        +fire
        +break_plan: Breaks
        +reason: str
        +running: bool
        +seed: int
        +risky_steps: int
        +agents, heuristics, fires, winds, breaks, speeds: Choice
        +switch(choice, label)
        +next_agent() next_heuristic() next_fire()
        +next_wind() next_breaks() next_seed() next_speed()
        +toggle_fire(cell)
        +clear_fire()
        +toggle_run()
        +step()
        +step_once()
        +tick()
        +play()
        +reset(note)
    }
    class Choice {
        +options: dict
        +index: int
        +name: str
        +value
        +next()
        +pick(name)
    }
    class rules {
        <<module>>
        +target(cell, action)
        +neighbors(cell)
        +is_floor(state, cell)
        +legal_actions(state)
        +result(state, action)
        +risk(state, cell)
        +flammable(state, cell)
        +rescued(state)
        +outcome(state)
        +score(state)
    }
    class maps {
        <<module>>
        +parse_map(text) State
        +load_map(path) State
    }
    class Rng {
        +random()
        +choice(items)
    }
    class StaticFire {
        +name
        +idea
        +step(state, rng, wind)
    }
    class SteadyFire
    class RandomFire
    class Agent {
        +name
        +idea
        +act(state) action, lý do
    }
    class State
    class Action

    Session o-- State
    Session *-- Choice : 6 ô lựa chọn
    Session --> Agent : hỏi nước đi
    Session --> StaticFire : cho lửa lan
    Session --> SteadyFire
    Session --> RandomFire
    Session ..> rules
    maps ..> State : tạo
    RandomFire --> Rng
    StaticFire ..> rules
    SteadyFire ..> rules
    RandomFire ..> rules
    rules ..> State
    rules ..> Action
```

## Controller: các bộ não của lính

```mermaid
classDiagram
    direction TB

    class Agent {
        <<interface>>
        +name: str
        +idea: str
        +act(state) action, lý do
    }
    class ReflexAgent {
        +rng: Rng
    }
    class RandomAgent {
        +rng: Rng
    }
    class SearchAgent {
        +heuristic
        +plan: Plan
        +replans: int
        +total_expanded: int
        +solve(problem) Plan
        +needs_new_plan(state) bool
    }
    class BfsAgent
    class DfsAgent
    class DfsTreeAgent
    class UcsAgent
    class GreedyAgent
    class AStarAgent

    Agent <|.. ReflexAgent
    Agent <|.. RandomAgent
    Agent <|.. SearchAgent
    SearchAgent <|-- BfsAgent
    SearchAgent <|-- DfsAgent
    SearchAgent <|-- DfsTreeAgent
    SearchAgent <|-- UcsAgent
    SearchAgent <|-- GreedyAgent
    SearchAgent <|-- AStarAgent
```

Mỗi lớp con chỉ viết lại đúng một hàm `solve`.

## Controller: tìm kiếm (chương 3)

```mermaid
classDiagram
    direction LR

    class Problem {
        +initial_state: State
        +targets: Set~Cell~
        +step_cost
        +goal_test(state) bool
        +successors(node) List~Node~
    }
    class Node {
        +state: State
        +parent: Node
        +action: Action
        +path_cost: float
        +depth: int
        +trace() actions, cells
    }
    class Plan {
        +actions: List~Action~
        +cells: List~Cell~
        +expanded_cells: Set~Cell~
        +expanded: int
        +generated: int
        +max_frontier: int
        +cost: float
        +milliseconds: float
        +found: bool
    }
    class search {
        <<function>>
        +search(problem, frontier, remember, depth_limit) Plan
        +bfs(problem)
        +dfs(problem)
        +dfs_tree(problem)
        +ucs(problem)
        +greedy(problem, h)
        +astar(problem, h)
    }
    class Fifo {
        +push(node)
        +pop() Node
    }
    class Lifo
    class Cheapest {
        +key
    }
    class heuristics {
        <<function>>
        +h_zero(state, problem)
        +h_manhattan(state, problem)
        +h_fire_aware(state, problem)
    }
    class State

    Fifo <|-- Lifo
    search ..> Problem : giải
    search ..> Plan : trả về
    search --> Fifo : BFS
    search --> Lifo : DFS
    search --> Cheapest : UCS, Greedy, A*
    search ..> heuristics : Greedy, A*
    Problem ..> Node : sinh
    Node o-- State
```

Khác biệt duy nhất giữa sáu thuật toán là chúng đưa cho `search` loại hàng chờ nào.

## Controller: tìm kiếm cục bộ (chương 4)

```mermaid
classDiagram
    direction LR

    class Scorer {
        +level: State
        +best: float
        +history: List~float~
        +spent: bool
        +__call__(cells) float
    }
    class Breaks {
        <<frozen>>
        +cells: Set~Cell~
        +value: float
        +history: Tuple~float~
    }
    class local_search {
        <<function>>
        +candidates(level) List~Cell~
        +damage(level, cells, wind, rng) float
        +neighbours(cells, pool, rng, count)
        +random_search(score, pool, rng)
        +hill_climbing(score, pool, rng)
        +local_beam(score, pool, rng)
        +simulated_annealing(score, pool, rng)
        +plan_breaks(method, level, wind, seed) Breaks
    }
    class RandomFire
    class State

    local_search ..> Scorer : chấm điểm
    local_search ..> Breaks : trả về
    Scorer ..> RandomFire : thả lửa cháy tự do
    Scorer ..> State
```

Bốn thuật toán dùng chung một `Scorer`, nên được đúng bằng nhau số lần chấm điểm.

## View: hiển thị

```mermaid
classDiagram
    direction LR
    class App {
        +session: Session
        +painter: Painter
        +buttons
        +press(name)
        +click(pos)
        +handle(event)
        +run()
    }
    class Painter {
        +draw()
        +draw_cell(state, cell)
        +draw_plan()
        +draw_convergence()
        +draw_buttons()
        +draw_notes(state)
        +write(text, y)
    }
    class Session
    App *-- Painter
    App --> Session : bấm nút
    Painter --> Session : chỉ đọc
```

App nhận chuột và bàn phím, Painter chỉ vẽ. Không lớp nào sửa state.

## Sẽ thêm (đều thuộc controller, trừ phần vẽ)

| Ngày | Thêm |
|---|---|
| 5 | Minimax, Alpha-Beta, Expectimax |
| 6 | CSP và các bộ giải, online search |
| 7 | AICommander |
