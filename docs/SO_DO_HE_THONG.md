# Sơ đồ hệ thống

## 1. Ba lớp

Mũi tên "A → B" nghĩa là A gọi hoặc đọc B. Chiều ngược lại bị cấm (có test kiểm tra).

```mermaid
flowchart TB
    U(["Người xem"])
    subgraph V["View (pygame)"]
        APP["app.py: cửa sổ, chuột, bàn phím"]
        PA["painter.py: vẽ bản đồ và bảng"]
    end
    subgraph C["Controller"]
        SES["session.py: vận hành ván"]
        AG["agents.py: phe lính chọn hành động"]
        SR["search.py: BFS, DFS, UCS, Greedy, A*"]
        LS["local_search.py: HC, Beam, SA"]
        FI["fire.py: phe lửa lan"]
        RU["rules.py: luật và điểm"]
        MP["maps.py: đọc bản đồ"]
    end
    subgraph M["Model"]
        ST["State"]
        AC["Action"]
    end
    F[("data/map01.txt")]

    U -- "chuột, phím" --> APP
    APP --> PA
    APP --> SES
    PA --> SES
    PA --> RU
    PA --> ST
    SES --> LS
    LS --> FI
    SES --> AG
    SES --> FI
    SES --> RU
    AG --> SR
    AG --> RU
    SR --> RU
    FI --> RU
    RU --> ST
    RU --> AC
    MP --> F
    MP --> ST
```

`run_experiments.py` gọi thẳng Session, không qua View, nên chạy được hàng trăm ván
mà không cần mở cửa sổ:

```mermaid
flowchart LR
    RE["run_experiments.py"] --> SE["Session.play()"]
    SE --> CSV[("results/day2.csv")]
```

## 2. Một lượt chạy

```mermaid
sequenceDiagram
    participant V as View
    participant S as Session
    participant A as Agent
    participant SR as search
    participant R as rules
    participant F as fire

    V->>S: tick()
    S->>A: act(state)
    alt kế hoạch cũ còn dùng được
        A->>A: lấy bước tiếp theo
    else hết kế hoạch, hoặc lửa bén vào đường
        A->>SR: bfs / ucs / astar(problem)
        SR->>R: legal_actions, result
        SR-->>A: Plan (đường đi + số node đã mở)
    end
    A-->>S: (hành động, lý do)
    S->>R: result(state, hành động)
    R-->>S: state sau khi lính đi
    S->>F: step(state, rng, gió)
    F-->>S: state sau khi lửa lan
    V->>S: đọc state và lý do
    V->>V: vẽ lại
```

## 3. Trạng thái một ván

```mermaid
stateDiagram-v2
    [*] --> DatLua
    DatLua --> DangChay: Chạy
    DatLua --> TamDung: Từng bước
    DangChay --> TamDung: Tạm dừng
    TamDung --> DangChay: Chạy
    DangChay --> KetThuc: thắng hoặc hết lượt
    TamDung --> KetThuc: thắng hoặc hết lượt
    KetThuc --> DatLua: Làm lại
    TamDung --> DatLua: Làm lại
    DangChay --> DatLua: Làm lại
```
