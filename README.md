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
| Phe lính | | Reflex, Ngẫu nhiên, BFS, DFS, DFS trên cây, UCS, Greedy, A* |
| Heuristic | | Không dùng, Manhattan, né lửa (chỉ Greedy và A* dùng) |
| Phe lửa | | Đứng yên, lan đều, lan ngẫu nhiên |
| Gió | | Không gió, lên, xuống, trái, phải |
| Hầm chắn lửa | | Cách chọn nhà để dỡ: ngẫu nhiên, Hill-climbing, Local beam, SA |
| Seed | | Đổi may rủi; cùng seed thì ván chạy lại y hệt |
| Tốc độ | | 2, 5 hoặc 12 lượt mỗi giây |

## Luật tóm tắt
Mỗi lượt lính đi 1 ô, phun 1 ô kề bên, hoặc chờ; rồi lửa lan sang nhà gỗ kề bên.
Bước vào ô nạn nhân là cứu được. Cứu hết thì thắng. Thua khi lửa bắt tới nạn nhân
hoặc tới lính, hoặc quá 100 lượt. Đầy đủ: [docs/LUAT_CHOI.md](docs/LUAT_CHOI.md).

## Thí nghiệm

```bash
python run_experiments.py 100
```

Chạy mọi tổ hợp phe lính × phe lửa trên 100 seed, không mở cửa sổ, ghi `results/day2.csv`.

Tỉ lệ thắng của phe lính, lửa lan ngẫu nhiên:

| Phe lính | Đứng yên | Lan đều | Lan ngẫu nhiên | Node mở TB |
|---|---|---|---|---|
| A*, UCS | 100% | 100% | 50% | 33 / 136 |
| BFS, Greedy | 100% | 100% | 48% | 153 / 22 |
| Reflex | 100% | 26% | 20% | 0 |
| DFS | 100% | 0% | 0% | 29 |

A* ra đúng đường rẻ như UCS mà chỉ mở khoảng một phần tư số node.

Dỡ nhà làm hầm chắn lửa trước khi chạy (A*, lửa lan ngẫu nhiên):

| Cách chọn hầm | Thắng | Thiệt hại ước tính |
|---|---|---|
| không dỡ nhà | 50% | 122 |
| Đặt ngẫu nhiên | 90% | 47 |
| Hill-climbing | 90% | 38 |
| Local beam | 97% | 18 |
| Simulated annealing | 95% | 18 |

Chi tiết: [ngày 3](docs/NGAY_3.md) · [ngày 4](docs/NGAY_4.md).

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
│   ├── fire.py        # phe lửa: đứng yên, lan đều, lan ngẫu nhiên, gió
│   ├── search.py      # Problem, Node, BFS, DFS, UCS, Greedy, A*, heuristic
│   ├── local_search.py # chọn chỗ dỡ nhà: HC, Local beam, SA
│   ├── choice.py      # một ô lựa chọn bấm để đổi vòng
│   ├── session.py     # vận hành một ván
│   ├── agents.py      # các "bộ não" của lính
│   ├── maps.py        # đọc bản đồ ASCII
│   └── rng.py         # ngẫu nhiên có seed
└── view/
    ├── app.py         # cửa sổ, chuột, bàn phím
    └── painter.py     # vẽ bản đồ và bảng bên phải
```

Sơ đồ: [hệ thống](docs/SO_DO_HE_THONG.md) · [class diagram](CLASS_DIAGRAM.md)
Ghi chú từng ngày: [ngày 1](docs/NGAY_1.md) · [ngày 2](docs/NGAY_2.md) ·
[ngày 3](docs/NGAY_3.md) · [ngày 4](docs/NGAY_4.md)

## Các nhóm thuật toán và lộ trình

| Ngày | Nội dung | Học được gì | Trạng thái |
|---|---|---|---|
| 1 (25/12) | Khung, đặt lửa, Reflex, Ngẫu nhiên | Agent phản xạ | Xong |
| 2 (26/12) | Lửa lan, gió, chạy không giao diện, ghi CSV | Môi trường động, seed | Xong |
| 3 (27/12) | BFS, DFS, UCS, Greedy, A*, 3 heuristic | Tìm kiếm mù và có thông tin | Xong |
| 4 (28/12) | Hill-climbing, Local beam, Simulated annealing | Tìm kiếm cục bộ | Xong |
| 5 (29/12) | Minimax, Alpha-Beta, Expectimax | Đối kháng | Chưa |
| 6 (30/12) | Backtracking, FC, AC-3, Min-conflicts; online search | CSP, môi trường phức tạp | Chưa |
| 7 (31/12) | AICommander, thí nghiệm, demo | Ghép hệ thống | Chưa |
