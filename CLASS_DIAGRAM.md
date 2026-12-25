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

## Controller: tính toán và vận hành

```mermaid
classDiagram
    direction LR
    class Session {
        +level: State
        +state: State
        +agent
        +reason: str
        +running: bool
        +seed: int
        +toggle_fire(cell)
        +clear_fire()
        +next_agent()
        +next_speed()
        +toggle_run()
        +step()
        +step_once()
        +tick()
        +reset()
    }
    class rules {
        <<module>>
        +target(cell, action)
        +is_floor(state, cell)
        +legal_actions(state)
        +result(state, action)
        +rescued(state)
        +outcome(state)
        +score(state)
    }
    class maps {
        <<module>>
        +parse_map(text) State
        +load_map(path) State
    }
    class ReflexAgent {
        +name
        +idea
        +act(state)
    }
    class RandomAgent {
        +name
        +idea
        +act(state)
    }
    class Rng {
        +random()
        +choice(items)
    }
    class Problem {
        +initial_state: State
        +goal_test
        +successors(node)
    }
    class Node {
        +state: State
        +parent: Node
        +action: Action
        +path_cost: int
        +path()
    }
    class State
    class Action

    Session --> ReflexAgent : dùng
    Session --> RandomAgent : dùng
    Session ..> rules
    Session o-- State
    maps ..> State : tạo
    ReflexAgent --> Rng
    RandomAgent --> Rng
    ReflexAgent ..> rules
    RandomAgent ..> rules
    ReflexAgent ..> Action : trả về
    RandomAgent ..> Action : trả về
    rules ..> State
    rules ..> Action
    Problem ..> Node : sinh
    Problem ..> rules
    Node o-- State
```

`act(state)` trả về (hành động, lý do). `Problem` và `Node` sẽ được dùng từ ngày 3.

## View: hiển thị

```mermaid
classDiagram
    direction LR
    class App {
        +session: Session
        +buttons
        +press(name)
        +click(pos)
        +draw()
        +run()
    }
    class Session
    App --> Session : gọi và đọc
```

## Sẽ thêm (đều thuộc controller, trừ phần vẽ)

| Ngày | Thêm |
|---|---|
| 2 | Mô hình lửa lan, ghi metrics |
| 3 | BFS, DFS, UCS, Greedy, A*, heuristic |
| 4 | Hill-climbing, Local beam, Simulated annealing |
| 5 | Minimax, Alpha-Beta, Expectimax |
| 6 | CSP và các bộ giải, online search |
| 7 | AICommander |
