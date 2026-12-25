# Sơ đồ hệ thống

## 1. Ba lớp

Mũi tên "A → B" nghĩa là A gọi hoặc đọc B. Chiều ngược lại bị cấm (có test kiểm tra).

```mermaid
flowchart TB
    U(["Người xem"])
    subgraph V["View (pygame)"]
        APP["app.py: vẽ bản đồ, nút bấm, lời giải thích"]
    end
    subgraph C["Controller"]
        SES["session.py: vận hành ván"]
        AG["agents.py: chọn hành động"]
        RU["rules.py: luật và điểm"]
        MP["maps.py: đọc bản đồ"]
    end
    subgraph M["Model"]
        ST["State"]
        AC["Action"]
    end
    F[("data/map01.txt")]

    U -- "chuột, phím" --> APP
    APP --> SES
    APP --> RU
    APP --> ST
    SES --> AG
    SES --> RU
    AG --> RU
    RU --> ST
    RU --> AC
    MP --> F
    MP --> ST
```

`search.py` (Problem, Node) thuộc controller, chưa được nối vào ván chơi cho tới ngày 3.

## 2. Một lượt chạy

```mermaid
sequenceDiagram
    participant V as View
    participant S as Session
    participant A as Agent
    participant R as rules

    V->>S: tick()
    S->>A: act(state)
    A->>R: legal_actions(state)
    R-->>A: các việc làm được
    A-->>S: (hành động, lý do)
    S->>R: result(state, hành động)
    R-->>S: state mới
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
