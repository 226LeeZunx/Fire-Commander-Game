# Ngày 2: lửa lan, gió, seed và thí nghiệm

## Làm được gì
- Ba chế độ lửa: đứng yên, lan đều, lan ngẫu nhiên.
- Gió theo 4 hướng, ảnh hưởng tới hướng lửa lan.
- Thua khi lửa bắt tới nạn nhân hoặc tới lính.
- Chọn seed ngay trên giao diện; cùng seed thì ván chạy lại giống hệt.
- `run_experiments.py`: chạy hàng trăm ván không giao diện, ghi `results/day2.csv`.

## Chạy

    python -m fire_commander        # xem bằng mắt
    python run_experiments.py 50    # 50 seed mỗi tổ hợp, ghi CSV
    pytest

## Kết quả (50 seed mỗi tổ hợp, gió thổi sang phải, bản đồ ngày 3)

| Phe lính | Phe lửa | Thắng | Lượt TB | Điểm TB |
|---|---|---|---|---|
| Reflex | Đứng yên | 50/50 | 32,0 | 114,8 |
| Reflex | Lan đều | 13/50 | 30,5 | 19,7 |
| Reflex | Lan ngẫu nhiên | 10/50 | 34,0 | 26,4 |
| Ngẫu nhiên | Đứng yên | 0/50 | – | −60,9 |
| Ngẫu nhiên | Lan đều | 0/50 | – | −44,4 |
| Ngẫu nhiên | Lan ngẫu nhiên | 0/50 | – | −25,1 |

Đọc bảng: lửa lan làm Reflex tụt từ 100% xuống 20%. Chỗ mất đó là phần mà thuật
toán tìm đường của ngày 3 phải giành lại, và nó giành lại được phần lớn.

Số trong bảng đo trên bản đồ mới của ngày 3. Bản đồ ngày 2 nhỏ hơn nên Reflex
thắng nhiều hơn (64–80%).

## Danh sách kiểm tra
- [ ] Đổi "Phe lửa" sang "Lan ngẫu nhiên", bấm Chạy, thấy lửa loang ra
- [ ] Đổi "Gió" sang "thổi sang phải", thấy lửa loang về bên phải nhanh hơn
- [ ] Để lửa chạm nạn nhân, bảng bên phải báo "THUA: lửa bắt tới nạn nhân"
- [ ] Bấm Làm lại rồi Chạy: ván diễn ra y hệt
- [ ] Đổi Seed rồi Chạy: ván diễn ra khác
- [ ] `python run_experiments.py 20` in ra bảng và tạo `results/ket_qua.csv`
- [ ] `pytest` qua hết

## Vì sao chưa có khói
Khói chỉ có ý nghĩa khi lính không nhìn thấy cả bản đồ. Phần đó thuộc nhóm
"môi trường phức tạp", để chung với ngày 6.

## Cân bằng
Tham số đã dò: lan đều 5 lượt một lần, lan ngẫu nhiên 8% ngang gió, 18% xuôi gió,
2% ngược gió. Bản đồ được vẽ lại ở ngày 3, xem `NGAY_3.md`.
