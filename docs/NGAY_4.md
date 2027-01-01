# Ngày 4: tìm kiếm cục bộ (C3) và dọn lỗi

## Phần 1: sửa lỗi và dọn code

### Lỗi đã sửa

| Lỗi | Trước | Sau |
|---|---|---|
| Nút Seed làm sập game | `Session(level, 7)` rồi bấm Seed thì văng `ValueError: 7 is not in list` | Seed chạy vòng 1→5 từ bất kỳ số nào |
| "Bước liều" đếm sai | Đếm mọi lượt đứng cạnh lửa, kể cả lượt phun nước hay chờ, dù tên là "bước" | Chỉ đếm lượt thật sự bước chân vào ô nguy hiểm |
| Đổi chế độ giữa ván mà không báo | Bấm "Phe lửa" giữa chừng là ván nhảy về lượt 0, trông như lỗi | Bảng bên phải ghi "Đã đổi phe lửa thành ... Ván chạy lại từ đầu." |
| DFS trên cây giữ rác | Vẫn nhét state vào tập "đã gặp" dù không bao giờ tra | Chỉ nhớ khi tìm kiếm trên đồ thị |
| Tốc độ chạy sai | Chọn 12 lượt/giây chỉ chạy được khoảng 10 | Giữ phần dư thời gian giữa các khung hình |

### Dọn code
- Thêm `controller/choice.py`: một lớp `Choice` cho mọi nút "bấm để đổi vòng".
  Trước đây Session có 5 cặp `*_index` với `next_*` gần như giống hệt nhau.
- Tách `view/app.py` (192 dòng, làm 4 việc) thành `view/app.py` (cửa sổ, chuột, bàn phím)
  và `view/painter.py` (vẽ bản đồ và bảng).
- Đổi `agent_index = AGENTS.index(AStarAgent)` thành `agents.pick("A*")` ở test và script.
- Thêm bài kiểm tra dồn: chạy mọi tổ hợp, bấm nút và click bản đồ ngẫu nhiên 4000 lần.

## Phần 2: tìm kiếm cục bộ

### Bài toán
Trước khi chạy, đội cứu hỏa được dỡ **4 căn nhà** thành khoảng trống. Lửa không
vượt qua khoảng trống được. Chọn 4 căn nào?

Đây không phải bài toán tìm đường: không có điểm đầu điểm cuối, chỉ có một
phương án và một hàm chấm điểm. Đó là lý do phải dùng tìm kiếm cục bộ.

### Hàm mục tiêu (Monte Carlo)
Với một phương án, thả cho lửa cháy tự do 40 lượt, **6 lần** với số ngẫu nhiên khác nhau,
rồi lấy trung bình của `số ô cháy + 50 × số nạn nhân bị lửa bắt`. Điểm càng nhỏ càng tốt.

Hàm này có nhiễu: cùng một phương án chấm hai lần ra hai số hơi khác nhau. Đó là
điều bình thường của Monte Carlo, và là một phần của bài học.

### Bốn cách chọn
Cả bốn được dùng đúng **80 lần chấm điểm**, nên so sánh mới công bằng.

| Cách | Làm gì |
|---|---|
| Đặt ngẫu nhiên | Bốc bừa, không sửa gì. Đây là mốc so sánh |
| Hill-climbing | Mỗi bước thử 6 hàng xóm, đi sang cái tốt nhất. Hết đà thì nhảy chỗ khác leo lại |
| Local beam | Giữ cùng lúc 3 phương án tốt nhất thay vì 1 |
| Simulated annealing | Lúc còn "nóng" thì chịu đi cả nước xấu để thoát đỉnh địa phương |

Hàng xóm của một phương án là đổi đúng một căn nhà đã chọn sang căn khác.

## Kết quả (40 seed)

### Đường hội tụ: thiệt hại ước tính giảm dần

| Thuật toán | lần 1 | lần 20 | lần 40 | lần 80 |
|---|---|---|---|---|
| Đặt ngẫu nhiên | 96,0 | 58,5 | 53,0 | 47,5 |
| Hill-climbing | 96,0 | 58,1 | 47,4 | 38,1 |
| Local beam | 96,0 | 67,0 | 43,9 | **18,5** |
| Simulated annealing | 96,0 | 53,9 | 38,2 | **17,5** |

Không dỡ nhà thì thiệt hại trung bình là 122.

Đọc bảng: đặt ngẫu nhiên tụt nhanh lúc đầu rồi đứng im, vì nó chỉ ăn may. Ba
thuật toán kia vẫn cải thiện tới cuối. Local beam khởi đầu chậm hơn vì phải nuôi
3 phương án, nhưng về sau vượt lên.

### Thắng thật trong game (A*, lửa lan ngẫu nhiên, gió thổi sang phải)

| Cách chọn hầm | Thắng | Điểm TB | Bước liều TB |
|---|---|---|---|
| không dỡ nhà | 20/40 (50%) | 57,5 | 0,5 |
| Đặt ngẫu nhiên | 36/40 (90%) | 105,3 | 0,2 |
| Hill-climbing | 36/40 (90%) | 106,1 | 0,2 |
| **Local beam** | **39/40 (97%)** | **113,7** | 0,1 |
| Simulated annealing | 38/40 (95%) | 112,2 | 0,1 |

Ngày 3 A* dừng ở 50%. Dỡ 4 căn nhà đúng chỗ đưa nó lên 97%.

## Chạy

    python -m fire_commander        # bấm nút "Hầm chắn lửa" để chọn cách
    python run_experiments.py 40
    pytest

Chọn một cách dỡ nhà rồi nhìn: ô nâu xám là nhà đã dỡ, đồ thị dưới bản đồ là
đường hội tụ của thuật toán.

## Danh sách kiểm tra
- [ ] Bấm "Hầm chắn lửa" sang "Local beam": thấy 4 ô nâu xám và đồ thị hội tụ hiện ra
- [ ] Bấm Chạy: lửa bị chặn lại ở các ô đó
- [ ] Đổi sang "Đặt ngẫu nhiên": các ô rải lung tung, lửa vượt qua được
- [ ] Đổi Seed rồi xem lại: chỗ dỡ nhà khác đi, đồ thị hội tụ cũng khác
- [ ] Đổi "Phe lửa" giữa ván: bảng bên phải báo ván chạy lại từ đầu
- [ ] `python run_experiments.py 20` in ra cả bảng C3 và bảng hội tụ
- [ ] `pytest` qua hết 69 test

## Ghi chú hiệu năng
Tìm chỗ dỡ nhà tốn khoảng 250 ms. Session nhớ lại kết quả theo
(vị trí lửa, cách chọn, gió, seed), nên đổi phe lính hay tốc độ không tính lại.
