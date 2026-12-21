# 🚒 Fire Commander

> Game cứu hỏa theo lượt trên lưới 2D, dùng làm sân thử cho các thuật toán trong môn *Introduction to AI*: tìm kiếm, tìm kiếm cục bộ, thỏa mãn ràng buộc, đối kháng và tìm kiếm trong môi trường phức tạp.

![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Status](https://img.shields.io/badge/status-planning-orange)
![License](https://img.shields.io/badge/license-MIT-lightgrey)
![Code style](https://img.shields.io/badge/code%20style-ruff-informational)

---

## Mục lục

1. [Giới thiệu](#1-giới-thiệu)
2. [Trạng thái dự án](#2-trạng-thái-dự-án)
3. [Các case và thuật toán](#3-các-case-và-thuật-toán)
4. [Bắt đầu nhanh](#4-bắt-đầu-nhanh)
5. [Sử dụng](#5-sử-dụng)
6. [Kiến trúc hệ thống](#6-kiến-trúc-hệ-thống)
7. [Cấu trúc thư mục](#7-cấu-trúc-thư-mục)
8. [Cấu hình](#8-cấu-hình)
9. [Kiểm thử và chất lượng mã](#9-kiểm-thử-và-chất-lượng-mã)
10. [Thí nghiệm](#10-thí-nghiệm)
11. [Lộ trình](#11-lộ-trình)
12. [Quy ước đóng góp](#12-quy-ước-đóng-góp)
13. [Tài liệu](#13-tài-liệu)
14. [Giấy phép](#14-giấy-phép)
15. [Tài liệu tham khảo](#15-tài-liệu-tham-khảo)

---

## 1. Giới thiệu

Một khu phố đang cháy. Lửa lan theo gió và vật liệu, khói che tầm nhìn, nạn nhân đang chờ cứu. Bạn (hoặc AI) điều khiển đội cứu hỏa để cứu người và khống chế lửa trong số lượt giới hạn.

Mục tiêu của dự án là **mỗi khối thuật toán trong giáo trình giải một bài toán thật của game**, có thể quan sát, đo đạc và so sánh được:

- Chơi bằng tay, hoặc để AI chơi, hoặc đấu với "lửa thông minh".
- Hiển thị trực quan quá trình AI nghĩ: node đã mở, vùng belief, cây Minimax, đường cong hội tụ.
- Chạy thí nghiệm hàng loạt ở chế độ không giao diện, tái lập được nhờ seed cố định.

### Điểm nổi bật

- **Một giao diện chung cho mọi thuật toán** (`Problem`, `Game`, `CSP`, `Agent`) nên hoán đổi và so sánh dễ.
- **Trạng thái game bất biến** để thuật toán thử hàng nghìn nước đi giả định mà không phá state thật.
- **Tách logic khỏi hiển thị**: phần lõi không phụ thuộc pygame.
- **Có số liệu thật**: mỗi case có tiêu chí thành công đo được, ghi ra CSV.

---

## 2. Trạng thái dự án

🚧 **Đang ở giai đoạn lập kế hoạch.** Các lệnh trong tài liệu này là giao diện đích của dự án; chúng chỉ chạy được sau khi module tương ứng hoàn thành (xem [Lộ trình](#11-lộ-trình)).

| Module | Trạng thái |
|---|---|
| Thiết lập dự án | ⬜ Chưa làm |
| `domain` (luật game) | ⬜ Chưa làm |
| `agents` (PEAS) | ⬜ Chưa làm |
| `simulation` (lửa, gió, khói) | ⬜ Chưa làm |
| `ai/search` | ⬜ Chưa làm |
| `ai/local_search` | ⬜ Chưa làm |
| `ai/csp` | ⬜ Chưa làm |
| `ai/adversarial` | ⬜ Chưa làm |
| `ai/complex_env` | ⬜ Chưa làm |
| AICommander + giao diện | ⬜ Chưa làm |
| Thí nghiệm và báo cáo | ⬜ Chưa làm |

---

## 3. Các case và thuật toán

| Case | Kịch bản | Khối thuật toán | Thuật toán | Module |
|---|---|---|---|---|
| **C1** | Lửa đứng yên, tìm đường tới nạn nhân | Uninformed search | BFS, DFS (tree/graph) | `ai/search` |
| **C2** | Lửa lan, tránh khói, tìm đường tối ưu | Informed search | UCS, Greedy, A*, sinh heuristic | `ai/search` |
| **C3** | Đặt xe và hầm chắn lửa trước khi cháy | Local search | Hill-climbing, Local beam, Simulated annealing | `ai/local_search` |
| **C4** | Phân công đội, sinh màn hợp lệ | CSP | Backtracking, Forward checking, AC-3, Min-conflicts | `ai/csp` |
| **C5** | Lửa chọn hướng lan xấu nhất | Adversarial search | Minimax, Alpha-Beta, Expectimax | `ai/adversarial` |
| **C6a** | Cửa có thể kẹt hoặc mở | Complex env | AND-OR search | `ai/complex_env` |
| **C6b** | Phòng tối, không có cảm biến | Complex env | Sensorless search (belief state) | `ai/complex_env` |
| **C6c** | Chỉ thấy bán kính r | Complex env | Partially observable search | `ai/complex_env` |
| **C6d** | Bản đồ chưa biết | Complex env | Online DFS, LRTA* | `ai/complex_env` |
| **C7** | Ghép tất cả vào một ván | Tích hợp | `AICommander` | `agents/commander.py` |

### PEAS của agent chính

| | Nội dung |
|---|---|
| **P** | + người cứu, + ô còn nguyên; − ô cháy, − số lượt, − nước dùng, − máu mất |
| **E** | Lưới đô thị, vật liệu, gió, hydrant, nạn nhân, lửa và khói lan theo luật |
| **A** | Đi, phun nước, đào hầm chắn lửa, mở cửa, bế nạn nhân, nạp nước |
| **S** | Quan sát bán kính r, cảm biến nhiệt, bản đồ (nếu có), tiếng kêu cứu |

Chi tiết tính chất môi trường và tiêu chí thành công từng case: xem [`docs/design/PLAN.md`](docs/design/PLAN.md).

---

## 4. Bắt đầu nhanh

### Yêu cầu

- Python 3.11 trở lên
- `git`
- (Tùy chọn) `make`

### Cài đặt

```bash
git clone <URL-repo-của-bạn> fire-commander
cd fire-commander

python -m venv .venv
# Windows:  .venv\Scripts\activate
# Linux/macOS:  source .venv/bin/activate

pip install -e ".[dev]"
pre-commit install          # bật kiểm tra tự động trước khi commit
```

### Kiểm tra cài đặt

```bash
make test        # hoặc: pytest
make lint        # hoặc: ruff check . && ruff format --check .
```

---

## 5. Sử dụng

### Chạy game có giao diện

```bash
python -m fire_commander                                   # mở menu
python -m fire_commander --case c2 --agent astar --seed 42 # vào thẳng một case
python -m fire_commander --case c1 --agent human           # tự chơi bằng tay
```

### Chạy không giao diện (headless)

```bash
python -m fire_commander --case c5 --agent alphabeta --seed 7 --headless
```

### Chạy thí nghiệm

```bash
python scripts/run_case.py --case c3 --algo simulated_annealing --seeds 30
python scripts/run_all_experiments.py        # toàn bộ case, ghi vào results/
python scripts/make_report_figures.py        # xuất biểu đồ cho báo cáo
```

### Điều khiển khi tự chơi (dự kiến)

| Phím | Hành động |
|---|---|
| `↑ ↓ ← →` hoặc `W A S D` | Di chuyển |
| `Space` | Phun nước |
| `B` | Đào hầm chắn lửa |
| `E` | Mở cửa |
| `C` | Bế nạn nhân |
| `R` | Nạp nước (đứng cạnh hydrant) |
| `P` | Tạm dừng / chạy từng bước |
| `Esc` | Quay lại menu |

Phím có thể đổi trong `configs/keymap.yaml`.

---

## 6. Kiến trúc hệ thống

Mô hình: **game loop + state machine + tách lớp (layered / MVC) + Command pattern + Strategy pattern + data-driven**.

### 6.1 Các lớp và quy tắc phụ thuộc

```mermaid
flowchart TB
    subgraph PRES["presentation (pygame)"]
        R["renderer, hud, input"]
        V["viz: search, belief, tree, charts"]
    end
    subgraph APP["app"]
        G["game loop + state machine"]
        S["session, settings, events"]
    end
    subgraph AG["agents (PEAS)"]
        A["reflex, goal, utility, human"]
        C["AICommander"]
    end
    subgraph AI["ai (thuật toán)"]
        SE["search"]
        LS["local_search"]
        CS["csp"]
        AD["adversarial"]
        CE["complex_env"]
    end
    SIM["simulation: lửa, gió, khói"]
    DOM["domain: state, actions, rules, scoring"]

    PRES --> APP
    APP --> AG
    AG --> AI
    AI --> SIM
    AG --> SIM
    SIM --> DOM
    AI --> DOM
```

Mũi tên "A → B" nghĩa là A được phép `import` B, không ngược lại.

**Ba quy tắc bắt buộc:**
1. `domain`, `simulation`, `ai` **không** `import pygame`. Nhờ đó chạy được hàng nghìn ván headless.
2. `GameState` **bất biến và hashable**: mọi hàm trả về state mới.
3. Mọi ngẫu nhiên đi qua `Rng` có seed, không dùng `random` toàn cục.

### 6.2 Luồng xử lý một lượt chơi

```mermaid
sequenceDiagram
    participant UI as presentation
    participant S as Session
    participant Se as Sensor
    participant Ag as Agent
    participant AI as ai.*
    participant R as domain.rules
    participant F as simulation.FireModel

    loop mỗi lượt
        S->>Se: observe(state)
        Se-->>Ag: Percept
        Ag->>AI: solve(problem / game / csp)
        AI-->>Ag: action hoặc kế hoạch
        Ag-->>S: Action
        S->>R: apply_action(state, action)
        R-->>S: state mới
        S->>F: step(state, rng)
        F-->>S: state sau khi lửa lan
        S-->>UI: phát sự kiện + state
    end
```

### 6.3 Pipeline của AICommander (case C7)

```mermaid
flowchart LR
    L["Sinh/kiểm tra màn (CSP)"] --> P["Đặt xe, hầm chắn lửa (Local search)"]
    P --> T{{"Mỗi lượt"}}
    T --> D["Phân công đội (CSP)"]
    D --> M["Chọn chiến thuật (Minimax / Expectimax)"]
    M --> A["Tìm đường (A*)"]
    A --> X["Thực thi + lửa lan"]
    X --> Q{"Quan sát đầy đủ?"}
    Q -- Có --> T
    Q -- Không --> B["Belief / Online search"]
    B --> T
    X --> E{"Kết thúc?"}
    E -- Có --> O["Tính điểm + ghi log"]
```

### 6.4 Máy trạng thái của ứng dụng

```mermaid
stateDiagram-v2
    [*] --> Menu
    Menu --> Playing: chọn case
    Playing --> Paused: P
    Paused --> Playing: P
    Playing --> GameOver: thắng / thua / hết lượt
    GameOver --> Menu: Enter
    Menu --> [*]: thoát
```

### 6.5 Pipeline thí nghiệm

```mermaid
flowchart LR
    SC["scenarios.py<br/>case × thuật toán × seed"] --> RN["runner.py<br/>chạy headless"]
    RN --> CSV[("results/*.csv")]
    CSV --> AN["analysis.py<br/>trung bình, độ lệch"]
    AN --> PL["plots.py"]
    PL --> FIG["biểu đồ cho báo cáo"]
```

### 6.6 Giao diện chung của các thuật toán

```python
class Problem:   # search, local search, complex env
    initial_state; actions(s); result(s, a); goal_test(s); step_cost(s, a, s2)

class Game:      # adversarial
    to_move(s); actions(s); result(s, a); is_terminal(s); utility(s); eval(s)

class CSP:       # constraint satisfaction
    variables; domains; constraints

class Agent:     # PEAS
    perceive(percept); act() -> Action
```

---

## 7. Cấu trúc thư mục

```
fire-commander/
├── pyproject.toml
├── README.md
├── LICENSE
├── Makefile
├── .pre-commit-config.yaml
├── .github/workflows/ci.yml
│
├── src/fire_commander/
│   ├── __main__.py  cli.py
│   ├── domain/            # luật game thuần: state, actions, rules, scoring
│   ├── simulation/        # lửa, gió, khói
│   ├── agents/            # PEAS: sensors, các loại agent, AICommander
│   ├── ai/
│   │   ├── interfaces.py  metrics.py
│   │   ├── search/        # BFS, DFS, UCS, Greedy, A*
│   │   ├── local_search/  # HC, Local beam, SA
│   │   ├── csp/           # Backtracking, FC, AC-3, Min-conflicts
│   │   ├── adversarial/   # Minimax, Alpha-Beta, Expectimax
│   │   └── complex_env/   # AND-OR, sensorless, partial obs, online
│   ├── levels/            # parser, loader, generator, validator
│   ├── app/               # game loop, state machine, session
│   ├── presentation/      # renderer, hud, input, viz/
│   ├── experiments/       # runner, analysis, plots, ablation
│   └── utils/
│
├── configs/               # default.yaml, weights.yaml, cases/*.yaml
├── data/levels/           # bản đồ ASCII theo case
├── assets/                # sprite, font, âm thanh
├── scripts/               # run_case, run_all_experiments, ...
├── tests/                 # unit/, integration/, regression/
├── docs/                  # design/, algorithms/, adr/, report/
└── results/               # CSV và biểu đồ (không commit file lớn)
```

Chức năng từng file: xem [`docs/design/ARCHITECTURE_AND_TASKS.md`](docs/design/ARCHITECTURE_AND_TASKS.md).

---

## 8. Cấu hình

Mỗi case là một file YAML trong `configs/cases/`. Ví dụ `c2_spreading.yaml`:

```yaml
case: c2
level: data/levels/c2/map01.txt
seed: 42
max_turns: 40

sensor: full              # full | radius | none
fire:
  mode: deterministic     # deterministic | stochastic
  wind: { direction: E, strength: 0.3 }

agent:
  type: goal_based
  solver: astar           # bfs | dfs | ucs | greedy | astar
  heuristic: manhattan_smoke
  replan: true
```

**Bản đồ ASCII:**

```
#  tường        .  đường          W  nhà gỗ     B  nhà bê tông
g  cỏ           H  hydrant        D  cửa        F  lửa
V  nạn nhân     S  lính xuất phát ~  nước
```

Trọng số hàm đánh giá và hệ số lan lửa nằm ở `configs/weights.yaml`.

**Công thức điểm hiệu năng P:**

```
score = 50*rescued + 1*intact_cells − 2*burned_cells − 0.2*turns − 0.1*water_used − 5*hp_lost
```

---

## 9. Kiểm thử và chất lượng mã

| Công cụ | Việc | Lệnh |
|---|---|---|
| pytest | Test đơn vị, tích hợp, hồi quy | `make test` |
| pytest-cov | Độ phủ (mục tiêu ≥ 80% cho `domain`, `simulation`, `ai`) | `make cov` |
| ruff | Lint và format | `make lint` |
| mypy | Kiểm tra kiểu (strict cho `domain/`, `ai/`) | `make typecheck` |
| pre-commit | Chạy kiểm tra trước mỗi commit | tự động |

Các test quan trọng:
- Cùng seed phải cho cùng kết quả.
- Alpha-Beta cho giá trị bằng Minimax.
- Heuristic không vượt chi phí thật (admissible).
- Mọi nghiệm CSP qua validator độc lập.
- Mọi màn do generator sinh ra đều giải được.

---

## 10. Thí nghiệm

Mỗi case có tiêu chí thành công đo được (xem [`docs/design/PLAN.md`](docs/design/PLAN.md)). Ví dụ:

| Case | Thành công khi |
|---|---|
| C1 | BFS cho đường tối ưu bằng Dijkstra ở 100% bản đồ |
| C2 | A* tối ưu, mở ít hơn UCS ít nhất 50% node |
| C3 | Giảm ít nhất 30% diện tích cháy so với đặt ngẫu nhiên |
| C4 | Mọi nghiệm qua validator, giảm ít nhất 5 lần backtrack nhờ suy diễn |
| C5 | Alpha-Beta bằng Minimax, ít hơn ít nhất 50% node |
| C6 | Kế hoạch đúng với mọi kết quả, belief không loại nhầm |
| C7 | Thắng ít nhất 70% trên 20 màn ngẫu nhiên |

> Các ngưỡng là mục tiêu đề xuất, hiệu chỉnh sau lần chạy thử đầu tiên.

**Kết quả thực nghiệm:** _sẽ cập nhật bảng và biểu đồ tại đây khi có số liệu._

| Case | Thuật toán | Tỉ lệ thắng | Điểm TB | Node TB | Thời gian TB |
|---|---|---|---|---|---|
| _chưa có_ | | | | | |

Tái lập: `python scripts/run_all_experiments.py` (cùng seed cho cùng kết quả).

---

## 11. Lộ trình

```mermaid
gantt
    title Lộ trình Fire Commander (điều chỉnh ngày bắt đầu theo thực tế)
    dateFormat  YYYY-MM-DD
    axisFormat  %d/%m

    section Nền tảng
    P0 Dựng khung dự án                :p0,  2026-12-28, 2d
    M0 Domain + Agents + UI cơ bản      :m0,  after p0, 5d
    M1 Simulation (lửa, gió, khói)      :m1,  after m0, 7d

    section Thuật toán
    M3 Search (C1, C2)                  :m3,  after m1, 7d
    M4 Local search (C3)                :m4,  after m3, 7d
    M5 CSP + sinh màn (C4)              :m5,  after m4, 7d
    M6 Adversarial (C5)                 :m6,  after m5, 7d
    M7 Complex env (C6)                 :m7,  after m6, 7d

    section Tích hợp
    M8 AICommander + trực quan (C7)     :m8,  after m7, 7d
    M10 Thí nghiệm + báo cáo            :m10, after m8, 7d
```

### Checklist

- [ ] **P0** Dựng khung: repo, `pyproject.toml`, ruff/mypy/pytest, pre-commit
- [ ] **M0** `domain` + khung `agents` + UI cơ bản, chơi tay được
- [ ] **M1** `simulation`: lửa, khói lan, tái lập được theo seed
- [ ] **M3** `ai/search`: BFS, DFS, UCS, Greedy, A* → đạt tiêu chí C1, C2
- [ ] **M4** `ai/local_search`: HC, Beam, SA → đạt tiêu chí C3
- [ ] **M5** `ai/csp` + `levels/generator`: → đạt tiêu chí C4
- [ ] **M6** `ai/adversarial`: Minimax, Alpha-Beta, Expectimax → đạt tiêu chí C5
- [ ] **M7** `ai/complex_env`: AND-OR, sensorless, partial obs, online → đạt tiêu chí C6
- [ ] **M8** `AICommander` + trực quan hóa → đạt tiêu chí C7
- [ ] **M10** Thí nghiệm, báo cáo, video demo

**Quy tắc "xong" của một module:** (1) code, (2) test qua, (3) chạy được trong game, (4) ghi metrics ra CSV, (5) có một trang ghi chú trong `docs/algorithms/`.

**Nếu thiếu thời gian:** giữ C1, C2, C5 làm lõi; rút gọn C3 (chỉ đặt xe), C4 (chỉ phân công), C6 (chỉ 6c và 6d).

---

## 12. Quy ước đóng góp

**Nhánh**
- `main`: luôn chạy được và qua test.
- `feat/<module>`: mỗi module một nhánh (ví dụ `feat/ai-search`), gộp vào `main` bằng pull request.

**Commit** theo [Conventional Commits](https://www.conventionalcommits.org/):

```
feat(ai/search): add A* with consistent heuristic
fix(simulation): prevent fire spreading through concrete
test(csp): add AC-3 regression cases
docs(adr): record decision on immutable GameState
```

**Trước khi mở pull request**
- [ ] `make lint` và `make test` đều qua.
- [ ] Có test cho phần mới.
- [ ] Cập nhật tài liệu liên quan (`docs/algorithms/`, README nếu đổi cách dùng).
- [ ] Không có `import pygame` trong `domain`, `simulation`, `ai`.

**Phong cách mã:** `snake_case` cho hàm và biến, `PascalCase` cho lớp, type hints đầy đủ, mỗi file ≤ 300 dòng.

---

## 13. Tài liệu

| Tài liệu | Nội dung |
|---|---|
| [`docs/design/PLAN.md`](docs/design/PLAN.md) | Kế hoạch, PEAS, môi trường, thuật toán và tiêu chí thành công từng case |
| [`docs/design/ARCHITECTURE_AND_TASKS.md`](docs/design/ARCHITECTURE_AND_TASKS.md) | Kiến trúc chuẩn, chức năng từng module và từng file |
| `docs/algorithms/` | Ghi chú mỗi thuật toán: ý tưởng, độ phức tạp, tính đầy đủ/tối ưu, điểm yếu |
| `docs/adr/` | Nhật ký các quyết định kiến trúc |
| `docs/report/` | Báo cáo cuối kỳ |

---

## 14. Giấy phép

Phát hành theo giấy phép **MIT** (xem file `LICENSE`). Đổi nếu môn học hoặc nhà trường có yêu cầu khác.

---

## 15. Tài liệu tham khảo

- S. Russell, P. Norvig. *Artificial Intelligence: A Modern Approach*. Các chương về agent, tìm kiếm, tìm kiếm cục bộ, CSP và tìm kiếm đối kháng.
- Giáo trình và đề cương môn *Introduction to AI* (nguồn của danh sách thuật toán).

---

**Tác giả:** _<tên của bạn>_ · **Liên hệ:** _<email hoặc GitHub>_
