# Fire Commander — Class diagram chung

Sơ đồ lớp của các thực thể trong hệ thống, viết theo khuôn mô hình hóa của môn học (`Action` Enum, `State` có `__eq__`/`__hash__`, `Node`, `Problem`, thuật toán nhận `problem`).

Sơ đồ đi từ tổng quan đến chi tiết:

| # | Sơ đồ | Nội dung |
|---|---|---|
| 1 | Tổng quan | Các lớp chính và quan hệ giữa chúng |
| 2 | Domain | Ô, bản đồ, thực thể, trạng thái, luật, điểm |
| 3 | Simulation | Mô hình lửa, gió, khói |
| 4 | Agent và PEAS | Agent, cảm biến, percept, hành động |
| 5 | AI: lõi tìm kiếm | `Problem`, `Node`, `SearchSolver`, heuristic |
| 6 | AI: đối kháng và CSP | `Game`, `CSP`, ràng buộc, suy diễn |
| 7 | AI: môi trường phức tạp | Belief state, AND-OR, online search |
| 8 | Ứng dụng | Vòng lặp game, màn hình, phiên chơi, thí nghiệm |

**Ký hiệu:** `<|--` kế thừa · `<|..` cài đặt giao diện · `*--` chứa (thành phần) · `o--` gộp (tham chiếu) · `..>` phụ thuộc, sử dụng.

---

## 1. Tổng quan

```mermaid
classDiagram
    direction LR

    class State
    class Action
    class Rules
    class Scoring
    class FireModel
    class Sensor
    class Percept
    class Agent
    class Problem
    class Node
    class SearchSolver
    class Session
    class Renderer
    class LevelLoader

    LevelLoader ..> State : tạo
    Rules ..> State : biến đổi
    Rules ..> Action : nhận
    Scoring ..> State : chấm điểm
    FireModel ..> State : lửa lan

    Sensor ..> State : đọc
    Sensor ..> Percept : tạo
    Agent ..> Percept : nhận
    Agent ..> Action : trả về
    Agent ..> SearchSolver : gọi

    SearchSolver ..> Problem : giải
    Problem ..> State : dùng
    Node o-- State

    Session o-- State
    Session o-- Agent
    Session o-- Sensor
    Session o-- FireModel
    Session ..> Rules : dùng
    Renderer ..> State : vẽ
```

---

## 2. Domain: thực thể và luật game

```mermaid
classDiagram
    direction TB

    class TileType {
        <<enumeration>>
        ROAD
        GRASS
        WOOD_HOUSE
        CONCRETE_HOUSE
        WALL
        DOOR
        HYDRANT
        FIREBREAK
    }

    class MaterialProps {
        <<frozen>>
        +flammability: float
        +burn_turns: int
        +walkable: bool
        +blocks_fire: bool
    }

    class FireStatus {
        <<enumeration>>
        UNBURNED
        BURNING
        BURNED
    }

    class Direction {
        <<enumeration>>
        UP
        DOWN
        LEFT
        RIGHT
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
        DIG_UP
        DIG_DOWN
        DIG_LEFT
        DIG_RIGHT
        OPEN
        CARRY
        REFILL
        WAIT
    }

    class Position {
        <<frozen>>
        +row: int
        +col: int
        +neighbor(d: Direction) Position
    }

    class Grid {
        <<frozen>>
        +width: int
        +height: int
        +tiles: ndarray
        +in_bounds(p: Position) bool
        +tile_at(p: Position) TileType
        +neighbors(p: Position) List~Position~
        +with_tile(p: Position, t: TileType) Grid
    }

    class Wind {
        <<frozen>>
        +direction: Direction
        +strength: float
    }

    class Entity {
        <<abstract, frozen>>
        +id: int
        +pos: Position
    }

    class Unit {
        <<abstract, frozen>>
        +hp: int
        +water: int
        +max_water: int
    }

    class Firefighter {
        <<frozen>>
        +carrying: int
    }

    class FireTruck {
        <<frozen>>
    }

    class Victim {
        <<frozen>>
        +alive: bool
        +rescued: bool
    }

    class State {
        <<immutable>>
        +grid: Grid
        +fire: ndarray
        +burn_left: ndarray
        +smoke: ndarray
        +wind: Wind
        +units: List~Unit~
        +victims: List~Victim~
        +open_doors: Set~Position~
        +turn: int
        +equals(other: State) bool
        +hash() int
        +with_changes(changes) State
        +key() bytes
    }

    class Rules {
        <<module>>
        +legal_actions(s: State, unit_id: int) List~Action~
        +result(s: State, a: Action) State
        +is_goal(s: State) bool
        +is_terminal(s: State) bool
        +outcome(s: State) str
    }

    class Scoring {
        <<module>>
        +score(s: State) float
        +breakdown(s: State) dict
    }

    class Rng {
        +seed: int
        +random() float
        +choice(items) object
        +fork() Rng
    }

    Entity <|-- Unit
    Entity <|-- Victim
    Unit <|-- Firefighter
    Unit <|-- FireTruck

    Entity *-- Position
    Grid o-- TileType
    TileType ..> MaterialProps : props
    Wind o-- Direction
    Position ..> Direction

    State *-- Grid
    State *-- Wind
    State "1" o-- "1..*" Unit : units
    State "1" o-- "0..*" Victim : victims
    State ..> FireStatus : lớp lửa

    Rules ..> State
    Rules ..> Action
    Scoring ..> State
```

**Ghi chú thiết kế**
- Mọi lớp trong sơ đồ này là **bất biến**: đổi trạng thái nghĩa là tạo đối tượng mới (`with_changes`, `with_tile`).
- `State.equals` và `State.hash` tương ứng `__eq__` và `__hash__` trong Python; `hash` tính trên `tobytes()` của các lớp mảng, không dùng `str(array)`.
- `Hydrant` là một loại ô (`TileType.HYDRANT`), không phải thực thể riêng. Cửa mở/đóng lưu trong `State.open_doors`.
- `Rules` và `Scoring` là module hàm thuần (không giữ trạng thái), vẽ thành lớp chỉ để thấy phụ thuộc.

---

## 3. Simulation: mô hình lửa, gió, khói

```mermaid
classDiagram
    direction TB

    class FireModel {
        <<interface>>
        +step(s: State, rng: Rng) State
        +spread_distribution(s: State) dict
        +worst_case_spread(s: State) List~State~
    }

    class DeterministicFire {
        +seed: int
    }

    class StochasticFire {
        +n_samples: int
    }

    class SpreadRule {
        +spread_probability(s: State, src: Position, dst: Position) float
    }

    class SmokeModel {
        +diffuse(s: State) ndarray
        +damage(s: State, p: Position) int
        +visibility_radius(s: State, p: Position) int
    }

    class WindModel {
        +schedule: List~Wind~
        +wind_at(turn: int) Wind
    }

    class State
    class Rng

    FireModel <|.. DeterministicFire
    FireModel <|.. StochasticFire
    DeterministicFire o-- SpreadRule
    StochasticFire o-- SpreadRule
    DeterministicFire o-- SmokeModel
    StochasticFire o-- SmokeModel
    SpreadRule ..> WindModel
    FireModel ..> State
    StochasticFire ..> Rng
```

---

## 4. Agent và PEAS

```mermaid
classDiagram
    direction TB

    class Percept {
        <<frozen>>
        +turn: int
        +visible_cells: dict
        +hp: int
        +water: int
        +noise_direction: Direction
    }

    class Sensor {
        <<interface>>
        +observe(s: State, unit_id: int) Percept
    }

    class FullSensor
    class RadiusSensor {
        +radius: int
    }
    class NoSensor
    class NoisySensor {
        +error_rate: float
    }

    class Actuator {
        +validate(s: State, a: Action) bool
        +execute(s: State, a: Action) State
    }

    class Agent {
        <<abstract>>
        +name: str
        +perceive(p: Percept) void
        +act() Action
    }

    class ReflexAgent
    class ModelBasedAgent {
        -world_model: State
    }
    class GoalBasedAgent {
        +solver: SearchSolver
        -plan: List~Action~
        +replan() void
    }
    class UtilityBasedAgent {
        +solver: AdversarialSolver
        +game: Game
    }
    class HumanAgent {
        +pending_action: Action
    }
    class AICommander {
        +plan_turn(s: State) Action
    }

    class SearchSolver {
        <<interface>>
    }
    class AdversarialSolver {
        <<interface>>
    }
    class CSPSolver {
        <<interface>>
    }
    class BeliefSolver {
        <<interface>>
    }

    Sensor <|.. FullSensor
    Sensor <|.. RadiusSensor
    Sensor <|.. NoSensor
    Sensor <|.. NoisySensor
    Sensor ..> Percept : tạo

    Agent <|-- ReflexAgent
    Agent <|-- ModelBasedAgent
    Agent <|-- GoalBasedAgent
    Agent <|-- UtilityBasedAgent
    Agent <|-- HumanAgent
    Agent <|-- AICommander

    Agent ..> Percept : nhận
    Agent ..> Action : trả về
    Actuator ..> Action : kiểm tra, thực thi

    GoalBasedAgent o-- SearchSolver
    UtilityBasedAgent o-- AdversarialSolver
    AICommander o-- SearchSolver
    AICommander o-- AdversarialSolver
    AICommander o-- CSPSolver
    AICommander o-- BeliefSolver
```

**Ánh xạ PEAS:** P = `Scoring`; E = `State` + `FireModel`; A = `Actuator` + `Action`; S = `Sensor` + `Percept`.

---

## 5. AI: lõi tìm kiếm (C1, C2, C3)

Theo đúng khuôn môn học: `Problem`, `Node`, thuật toán nhận `problem`.

```mermaid
classDiagram
    direction TB

    class Problem {
        +initial_state: State
        +goal_test: Callable
        +actions: List~Action~
        +result_fn: Callable
        +step_cost: Callable
        +is_goal(s: State) bool
        +successors(s: State) List~Node~
    }

    class Node {
        +parent: Node
        +action: Action
        +state: State
        +path_cost: float
        +depth: int
        +path() List~Action~
    }

    class SearchResult {
        +solution: List~Action~
        +final_state: State
        +cost: float
        +metrics: Metrics
    }

    class Metrics {
        +nodes_expanded: int
        +nodes_generated: int
        +max_frontier: int
        +time_ms: float
    }

    class Frontier {
        <<abstract>>
        +push(n: Node) void
        +pop() Node
        +is_empty() bool
    }
    class QueueFrontier
    class StackFrontier
    class PriorityFrontier

    class SearchSolver {
        <<interface>>
        +solve(problem: Problem) SearchResult
    }

    class BFS
    class DFS
    class UCS
    class GreedyBestFirst
    class AStar
    class HillClimbing
    class LocalBeam {
        +k: int
    }
    class SimulatedAnnealing

    class Heuristic {
        <<interface>>
        +h(s: State) float
    }
    class ManhattanHeuristic
    class SmokeAwareHeuristic
    class RelaxedHeuristic

    class Objective {
        <<interface>>
        +evaluate(s: State) float
    }
    class ExpectedBurnedArea {
        +n_runs: int
    }

    class CoolingSchedule {
        <<interface>>
        +temperature(t: int) float
    }

    class Replanner {
        +should_replan(s: State) bool
    }

    SearchSolver <|.. BFS
    SearchSolver <|.. DFS
    SearchSolver <|.. UCS
    SearchSolver <|.. GreedyBestFirst
    SearchSolver <|.. AStar
    SearchSolver <|.. HillClimbing
    SearchSolver <|.. LocalBeam
    SearchSolver <|.. SimulatedAnnealing

    SearchSolver ..> Problem
    SearchSolver ..> SearchResult
    SearchResult *-- Metrics

    Problem ..> Node : sinh
    Node o-- State

    Frontier <|-- QueueFrontier
    Frontier <|-- StackFrontier
    Frontier <|-- PriorityFrontier
    BFS o-- QueueFrontier
    DFS o-- StackFrontier
    UCS o-- PriorityFrontier
    GreedyBestFirst o-- Heuristic
    AStar o-- Heuristic

    Heuristic <|.. ManhattanHeuristic
    Heuristic <|.. SmokeAwareHeuristic
    Heuristic <|.. RelaxedHeuristic

    HillClimbing o-- Objective
    LocalBeam o-- Objective
    SimulatedAnnealing o-- Objective
    SimulatedAnnealing o-- CoolingSchedule
    Objective <|.. ExpectedBurnedArea

    Replanner ..> SearchSolver
```

---

## 6. AI: đối kháng và CSP (C5, C4)

```mermaid
classDiagram
    direction TB

    class Game {
        <<interface>>
        +to_move(s: State) str
        +actions(s: State) List~Action~
        +result(s: State, a: Action) State
        +is_terminal(s: State) bool
        +utility(s: State) float
        +evaluate(s: State) float
    }

    class FireGame {
        +weights: dict
        +max_spread: int
    }

    class AdversarialSolver {
        <<interface>>
        +choose_action(g: Game, s: State, depth: int) Action
    }

    class Minimax
    class AlphaBeta
    class Expectimax
    class MoveOrdering {
        +order(s: State, actions: List~Action~) List~Action~
    }
    class TreeTrace {
        +nodes: List~dict~
        +pruned: List~dict~
    }

    class CSP {
        +variables: List~str~
        +domains: dict
        +constraints: List~Constraint~
        +is_consistent(assignment: dict) bool
        +neighbors(var: str) List~str~
    }

    class Constraint {
        <<interface>>
        +scope: List~str~
        +is_satisfied(assignment: dict) bool
    }
    class AllDifferent
    class MinCount
    class Reachable
    class Capacity

    class CSPSolver {
        <<interface>>
        +solve(csp: CSP) dict
    }
    class Backtracking
    class MinConflicts {
        +max_steps: int
    }

    class VariableOrdering {
        <<interface>>
    }
    class MRV
    class DegreeHeuristic
    class LCV

    class Inference {
        <<interface>>
        +infer(csp: CSP, var: str, value: object) bool
    }
    class ForwardChecking
    class AC3

    class CSPValidator {
        +validate(csp: CSP, assignment: dict) bool
    }

    Game <|.. FireGame
    AdversarialSolver ..> Game
    AdversarialSolver <|.. Minimax
    AdversarialSolver <|.. AlphaBeta
    AdversarialSolver <|.. Expectimax
    AlphaBeta o-- MoveOrdering
    Minimax ..> TreeTrace
    AlphaBeta ..> TreeTrace

    CSP o-- Constraint
    Constraint <|.. AllDifferent
    Constraint <|.. MinCount
    Constraint <|.. Reachable
    Constraint <|.. Capacity

    CSPSolver ..> CSP
    CSPSolver <|.. Backtracking
    CSPSolver <|.. MinConflicts
    Backtracking o-- VariableOrdering
    Backtracking o-- Inference
    VariableOrdering <|.. MRV
    VariableOrdering <|.. DegreeHeuristic
    VariableOrdering <|.. LCV
    Inference <|.. ForwardChecking
    Inference <|.. AC3
    CSPValidator ..> CSP
```

---

## 7. AI: môi trường phức tạp (C6)

```mermaid
classDiagram
    direction TB

    class BeliefState {
        <<frozen>>
        +states: Set~State~
        +predict(a: Action) BeliefState
        +update(p: Percept) BeliefState
        +is_singleton() bool
    }

    class ObservationModel {
        +probability(p: Percept, s: State) float
    }

    class NondeterministicResult {
        +results(s: State, a: Action) List~State~
    }

    class BeliefSolver {
        <<interface>>
    }

    class AndOrSearch {
        +solve(problem: Problem) ConditionalPlan
    }

    class ConditionalPlan {
        +action: Action
        +branches: dict
    }

    class SensorlessSearch {
        +solve(problem: Problem) List~Action~
    }

    class PartialObsSearch {
        +step(b: BeliefState, p: Percept) Action
    }

    class OnlineSearch {
        <<interface>>
        +act(p: Percept) Action
    }
    class OnlineDFS
    class LRTAStar {
        -H: dict
    }

    BeliefSolver <|.. AndOrSearch
    BeliefSolver <|.. SensorlessSearch
    BeliefSolver <|.. PartialObsSearch
    BeliefSolver <|.. OnlineSearch
    OnlineSearch <|.. OnlineDFS
    OnlineSearch <|.. LRTAStar

    AndOrSearch ..> NondeterministicResult
    AndOrSearch ..> ConditionalPlan : tạo
    SensorlessSearch o-- BeliefState
    PartialObsSearch o-- BeliefState
    PartialObsSearch o-- ObservationModel
    BeliefState ..> State
    BeliefState ..> Percept
```

---

## 8. Ứng dụng, hiển thị, thí nghiệm

```mermaid
classDiagram
    direction TB

    class GameLoop {
        +run() void
        -handle_input() void
        -update() void
        -render() void
    }

    class StateMachine {
        +push(s: Screen) void
        +pop() void
        +change(s: Screen) void
    }

    class Screen {
        <<abstract>>
        +enter() void
        +exit() void
        +update(dt: float) void
        +render() void
    }
    class MenuScreen
    class PlayingScreen
    class PausedScreen
    class GameOverScreen

    class Session {
        +state: State
        +agent: Agent
        +sensor: Sensor
        +fire_model: FireModel
        +step() State
        +run_headless() dict
    }

    class Settings {
        +case: str
        +seed: int
        +max_turns: int
        +load_case(name: str) Settings
    }

    class EventBus {
        +publish(e: Event) void
        +subscribe(kind: str, fn: Callable) void
    }

    class Recorder {
        +record(a: Action) void
        +save(path: str) void
    }

    class LevelLoader {
        +load(case: str, name: str) State
    }
    class LevelGenerator {
        +generate(params: dict, seed: int) State
    }

    class Renderer {
        +draw(s: State) void
    }
    class Hud {
        +draw(s: State) void
    }
    class InputMapper {
        +to_action(key: int) Action
    }
    class SearchViz
    class BeliefViz
    class TreeViz
    class LiveChart

    class ExperimentRunner {
        +run(case: str, algo: str, seeds: List~int~) void
    }
    class MetricsWriter {
        +write_row(row: dict) void
    }
    class Analysis {
        +summarize(path: str) dict
    }

    GameLoop o-- StateMachine
    StateMachine o-- Screen
    Screen <|-- MenuScreen
    Screen <|-- PlayingScreen
    Screen <|-- PausedScreen
    Screen <|-- GameOverScreen

    PlayingScreen o-- Session
    PlayingScreen o-- Renderer
    PlayingScreen o-- Hud
    PlayingScreen o-- InputMapper
    PlayingScreen o-- Recorder

    Session o-- Settings
    Session ..> LevelLoader
    LevelGenerator ..> LevelLoader
    Session ..> EventBus

    Renderer <.. SearchViz
    Renderer <.. BeliefViz
    Renderer <.. TreeViz
    Hud <.. LiveChart

    ExperimentRunner ..> Session
    ExperimentRunner ..> MetricsWriter
    Analysis ..> MetricsWriter
```

---

## 9. Từ điển lớp

| Lớp | Trách nhiệm | Thuộc tính chính | Vị trí |
|---|---|---|---|
| `TileType`, `MaterialProps` | Loại ô và tính chất vật liệu | flammability, burn_turns, walkable | `domain/tiles.py` |
| `Position`, `Direction` | Tọa độ và hướng | row, col | `domain/grid.py` |
| `Grid` | Bản đồ 2D bất biến | width, height, tiles | `domain/grid.py` |
| `Entity` → `Unit` → `Firefighter`, `FireTruck`; `Victim` | Thực thể trong game | id, pos, hp, water, alive | `domain/entities.py` |
| `Action` | Tập hành động (Enum) | 16 giá trị | `domain/actions.py` |
| `State` | Trạng thái toàn bộ, bất biến, hashable | grid, fire, smoke, units, victims, turn | `domain/state.py` |
| `Rules` | Áp dụng hành động, kiểm tra đích/kết thúc | `result`, `is_goal`, `is_terminal` | `domain/rules.py` |
| `Scoring` | Công thức điểm P | `score`, `breakdown` | `domain/scoring.py` |
| `Rng` | Ngẫu nhiên có seed | seed | `domain/rng.py` |
| `FireModel` (+2 chế độ), `SpreadRule`, `SmokeModel`, `WindModel` | Động lực môi trường | probability, schedule | `simulation/` |
| `Percept`, `Sensor` (+4 loại), `Actuator` | PEAS: S và A | visible_cells, radius | `agents/` |
| `Agent` (+6 loại) | Quyết định hành động | `perceive`, `act` | `agents/` |
| `Problem`, `Node`, `SearchResult`, `Metrics` | Khuôn bài toán và kết quả (theo môn học) | initial_state, goal_test, path_cost | `ai/interfaces.py`, `ai/search/node.py` |
| `SearchSolver` + BFS, DFS, UCS, Greedy, A*, HC, Beam, SA | Thuật toán tìm kiếm và cục bộ | solve(problem) | `ai/search/`, `ai/local_search/` |
| `Heuristic`, `Objective`, `CoolingSchedule` | Thành phần cắm vào thuật toán | h(s), evaluate(s) | `ai/search/heuristics.py`, `ai/local_search/` |
| `Game`, `FireGame`, `AdversarialSolver` (Minimax, AlphaBeta, Expectimax) | Đối kháng | utility, evaluate | `ai/adversarial/` |
| `CSP`, `Constraint`, `CSPSolver`, `Inference`, `VariableOrdering` | Thỏa mãn ràng buộc | variables, domains | `ai/csp/` |
| `BeliefState`, `AndOrSearch`, `SensorlessSearch`, `PartialObsSearch`, `OnlineSearch` | Môi trường phức tạp | states | `ai/complex_env/` |
| `Session`, `Settings`, `EventBus`, `Recorder` | Ghép và chạy một ván | state, agent, sensor | `app/` |
| `GameLoop`, `StateMachine`, `Screen` (+4 màn) | Khung ứng dụng | | `app/` |
| `Renderer`, `Hud`, `InputMapper`, `*Viz`, `LiveChart` | Hiển thị | | `presentation/` |
| `LevelLoader`, `LevelGenerator` | Nạp và sinh bản đồ | | `levels/` |
| `ExperimentRunner`, `MetricsWriter`, `Analysis` | Thí nghiệm | | `experiments/` |

## 10. Thống nhất tên với các tài liệu cũ

Khi chuyển sang khuôn môn học, các tên sau thay đổi so với `PLAN.md` và `ARCHITECTURE_AND_TASKS.md`:

| Tên cũ | Tên mới | Lý do |
|---|---|---|
| `GameState` | `State` | Khớp khuôn môn học |
| `Action` (lớp cơ sở + `Move`, `Spray`...) | `Action` (Enum) | Hành động không tham số, mỗi lệnh theo hướng |
| `Game` (vòng lặp ở `app/game.py`) | `GameLoop` | Tránh trùng với giao diện `Game` của đối kháng |
| `GameStateBase` | `Screen` | Tránh nhầm với `State` |
| `Hydrant` (thực thể) | `TileType.HYDRANT` | Hydrant đứng yên, là một loại ô |
| `Problem.goal_state` | `Problem.goal_test` | Đích của game là điều kiện |
