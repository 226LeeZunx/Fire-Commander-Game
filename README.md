# Fire Commander

Xem lính cứu hỏa và lửa tự chạy trên lưới 2D để **học các nhóm thuật toán AI**.
Bạn đặt lửa, chọn chế độ, bấm chạy, và đọc lý do của từng bước đi.

Nguyên tắc: **luật đơn giản, code đơn giản, dễ đọc**.

## Chạy

Cần Python 3.10 trở lên. Mở terminal trong thư mục dự án:

```bash
pip install pygame pytest
python -m fire_commander        # hoặc thêm đường dẫn bản đồ khác
pytest                          # chạy test
```

| Nút | Phím | Việc |
|---|---|---|
| Chạy / Tạm dừng | Space | Hai bên tự chạy |
| Từng bước | → | Đi đúng một lượt |
| Làm lại | R | Về đầu ván, giữ lửa đã đặt |
| Xóa hết lửa | | Xóa lửa trên bản đồ |
| Phe lính | | Đổi thuật toán của lính |
| Tốc độ | | 2, 5 hoặc 12 lượt mỗi giây |

## Luật tóm tắt
Mỗi lượt lính đi 1 ô, phun 1 ô kề bên, hoặc chờ. Bước vào ô nạn nhân là cứu được.
Cứu hết thì thắng, quá 100 lượt thì thua. Đầy đủ: [docs/LUAT_CHOI.md](docs/LUAT_CHOI.md).

## Kiến trúc: Model, Controller, View

| Lớp | Làm gì | Không được làm |
|---|---|---|
| `model` | Biểu diễn thực thể trong game: `State`, `Action` | Tính luật, vẽ |
| `controller` | Luật, thuật toán, đọc bản đồ, vận hành ván | Import pygame |
| `view` | Hiển thị và chuyển thao tác chuột/phím cho controller | Tự quyết định luật |

```
fire_commander/
├── __main__.py        # ghép ba lớp lại
├── model/
│   ├── action.py      # Action
│   └── state.py       # State, Cell
├── controller/
│   ├── rules.py       # luật, thắng thua, điểm
│   ├── session.py     # vận hành một ván
│   ├── agents.py      # Reflex, Ngẫu nhiên
│   ├── search.py      # Problem, Node
│   ├── maps.py        # đọc bản đồ ASCII
│   └── rng.py         # ngẫu nhiên có seed
└── view/
    └── app.py         # cửa sổ pygame
```

Sơ đồ: [hệ thống](docs/SO_DO_HE_THONG.md) · [class diagram](CLASS_DIAGRAM.md)

## Các nhóm thuật toán và lộ trình

| Ngày | Nội dung | Học được gì | Trạng thái |
|---|---|---|---|
| 1 (25/12) | Khung, đặt lửa, Reflex, Ngẫu nhiên | Agent phản xạ | Xong |
| 2 (26/12) | Lửa lan, chạy không giao diện, ghi CSV | Môi trường động, seed | Chưa |
| 3 (27/12) | BFS, DFS, UCS, Greedy, A* | Tìm kiếm mù và có thông tin | Chưa |
| 4 (28/12) | Hill-climbing, Local beam, Simulated annealing | Tìm kiếm cục bộ | Chưa |
| 5 (29/12) | Minimax, Alpha-Beta, Expectimax | Đối kháng | Chưa |
| 6 (30/12) | Backtracking, FC, AC-3, Min-conflicts; online search | CSP, môi trường phức tạp | Chưa |
| 7 (31/12) | AICommander, thí nghiệm, demo | Ghép hệ thống | Chưa |
