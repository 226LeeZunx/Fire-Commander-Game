# Ngày 3: tìm kiếm (C1 và C2)

## Làm được gì
- Sáu thuật toán tìm đường: BFS, DFS, DFS trên cây, UCS, Greedy, A*.
- Ba heuristic chọn ngay trên giao diện: không dùng, Manhattan, né lửa.
- Lính lập kế hoạch rồi đi theo, lửa bén vào đường thì lập lại.
- Vẽ ô thuật toán đã mở (ô vuông xanh) và đường nó định đi (chấm xanh sáng).
- `run_experiments.py` in bảng so sánh C1, C2 và bảng heuristic.

## Chạy

    python -m fire_commander              # bản đồ mặc định
    python -m fire_commander data/map02.txt
    python run_experiments.py 50
    pytest

## Chung một khung, khác mỗi hàng chờ
Cả sáu thuật toán gọi chung hàm `search` trong `controller/search.py`.
Khác biệt duy nhất là lấy node nào ra trước:

| Thuật toán | Hàng chờ | Lấy ra trước |
|---|---|---|
| BFS | hàng đợi | node vào trước |
| DFS | ngăn xếp | node vào sau |
| UCS | hàng đợi ưu tiên | g nhỏ nhất (chi phí đã đi) |
| Greedy | hàng đợi ưu tiên | h nhỏ nhất (đoán còn xa bao nhiêu) |
| A* | hàng đợi ưu tiên | g + h nhỏ nhất |

DFS trên cây giống DFS nhưng không nhớ ô đã gặp.

## Chi phí một bước
Đi một ô mất 1. Bước vào **nhà gỗ đang kề lửa** mất thêm 4 cho mỗi ngọn lửa kề bên,
vì đứng đó có thể bị lửa bắt. Đi trên đường không bao giờ rủi ro.
BFS và Greedy không nhìn chi phí này, UCS và A* thì có. Đó là chỗ C2 khác C1.

## Kết quả (50 seed, gió thổi sang phải)

### C1 — lửa đứng yên: ai tìm đường giỏi hơn

| Phe lính | Thắng | Lượt TB | Node mở TB |
|---|---|---|---|
| BFS | 50/50 | 21,0 | 178 |
| UCS | 50/50 | 21,0 | 176 |
| **A*** | **50/50** | **21,0** | **38** |
| Greedy | 50/50 | 21,0 | 24 |
| DFS | 50/50 | 85,0 | 109 |
| DFS trên cây | 0/50 | – | 1500 (hết ngân sách) |
| Reflex | 50/50 | 32,0 | 0 |

Đọc bảng: A* ra đúng đường như UCS mà chỉ mở 38 node thay vì 176, tức bớt 78%.
Greedy mở ít nhất nhưng không có gì bảo đảm đường tối ưu. DFS ra đường dài gấp bốn.
DFS trên cây không ra nổi đường nào vì cứ quay lại ô cũ.

### C2 — lửa lan ngẫu nhiên: ai biết tránh lửa

| Phe lính | Thắng | Bước liều TB | Node mở TB |
|---|---|---|---|
| **UCS** | **25/50** | **0,5** | 132 |
| **A*** | **25/50** | **0,6** | **32** |
| BFS | 24/50 | 1,1 | 148 |
| Greedy | 24/50 | 1,1 | 22 |
| Reflex | 10/50 | 1,2 | 0 |
| DFS | 0/50 | 0,0 | 29 |

"Bước liều" là số lần lính bước vào nhà gỗ đang kề lửa. UCS và A* đi liều bằng
một nửa BFS và Greedy, vì chỉ chúng nhìn chi phí. A* được cả hai: ít liều như UCS
mà mở ít node như Greedy.

### Thắng theo chế độ lửa

| Phe lính | Đứng yên | Lan đều | Lan ngẫu nhiên |
|---|---|---|---|
| A*, UCS | 100% | 100% | 50% |
| BFS, Greedy | 100% | 100% | 48% |
| Reflex | 100% | 26% | 20% |
| DFS | 100% | 0% | 0% |

### Greedy với 3 heuristic (lửa lan ngẫu nhiên)

| Heuristic | Thắng | Node mở TB | Bước liều TB |
|---|---|---|---|
| không dùng | 24/50 | 148 | 1,1 |
| Manhattan | 24/50 | 22 | 1,1 |
| né lửa | 25/50 | 21 | 0,5 |

Heuristic "không dùng" biến A* thành đúng UCS và biến Greedy thành tìm mù.
"Né lửa" đoán quá chi phí thật nên không bảo đảm đường rẻ nhất, đổi lại Greedy
bớt được một nửa số bước liều.

## Bản đồ thứ hai
`data/map02.txt` có thêm một đám lửa ngay cạnh lối vào nhà của nạn nhân dưới phải.
Mở nó với **lửa đứng yên** để thấy rõ nhất chỗ UCS khác BFS:

| Phe lính | Lượt | Bước liều |
|---|---|---|
| BFS, Greedy | 21 | 1,0 |
| UCS, A* | 23 | 0,0 |

UCS chịu đi vòng thêm 2 lượt để không phải bước qua ô kề lửa.

## Danh sách kiểm tra
- [ ] Bấm "Phe lính" tới A*, bấm Chạy: thấy ô vuông xanh (node đã mở) và chấm xanh (đường đi)
- [ ] Đổi sang BFS: nhiều ô vuông xanh hơn hẳn, bảng bên phải ghi số node lớn hơn
- [ ] Đổi sang Greedy: rất ít ô xanh
- [ ] Đổi sang "DFS trên cây": báo mở 1500 node mà không có đường
- [ ] Đổi Heuristic sang "không dùng" khi đang dùng A*: số node tăng lên bằng UCS
- [ ] Để lửa lan chặn đường, bảng báo "Lập kế hoạch: mở ... node"
- [ ] `python run_experiments.py 20` in ra bốn bảng
- [ ] `pytest` qua hết 51 test

## Vì sao bản đồ đổi
Bản đồ cũ nhỏ quá, lính tới nơi trong 19 lượt nên lửa chưa kịp ảnh hưởng, và mọi
thuật toán ra cùng một kết quả. Bản đồ mới rộng hơn (16×14), ba nạn nhân nằm xa nhau,
hai đám lửa, nên mới thấy được khác biệt. Số liệu ngày 2 đã đo lại theo bản đồ này.
