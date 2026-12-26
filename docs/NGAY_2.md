# Ngày 2: lửa lan, gió, seed và thí nghiệm

## Làm được gì
- Ba chế độ lửa: đứng yên, lan đều, lan ngẫu nhiên.
- Gió theo 4 hướng, ảnh hưởng tới hướng lửa lan.
- Thua khi lửa bắt tới nạn nhân hoặc tới lính.
- Chọn seed ngay trên giao diện; cùng seed thì ván chạy lại giống hệt.
- `run_experiments.py`: chạy hàng trăm ván không giao diện, ghi `results/day2.csv`.

## Chạy

    python -m fire_commander        # xem bằng mắt
    python run_experiments.py 100   # 100 seed mỗi tổ hợp, ghi CSV
    pytest

## Kết quả (100 seed mỗi tổ hợp, gió thổi sang phải)

| Phe lính | Phe lửa | Thắng | Lượt TB | Điểm TB |
|---|---|---|---|---|
| Reflex | Đứng yên | 100/100 | 27,5 | 122,2 |
| Reflex | Lan đều | 80/100 | 27,8 | 88,3 |
| Reflex | Lan ngẫu nhiên | 64/100 | 27,8 | 70,0 |
| Ngẫu nhiên | Đứng yên | 0/100 | – | −77,5 |
| Ngẫu nhiên | Lan đều | 0/100 | – | −64,2 |
| Ngẫu nhiên | Lan ngẫu nhiên | 0/100 | – | −60,7 |

Đọc bảng: lửa lan làm Reflex tụt từ 100% xuống 64%. Chỗ mất 36% đó là phần mà
thuật toán tìm đường của ngày 3 phải giành lại.

## Danh sách kiểm tra
- [ ] Đổi "Phe lửa" sang "Lan ngẫu nhiên", bấm Chạy, thấy lửa loang ra
- [ ] Đổi "Gió" sang "thổi sang phải", thấy lửa loang về bên phải nhanh hơn
- [ ] Để lửa chạm nạn nhân, bảng bên phải báo "THUA: lửa bắt tới nạn nhân"
- [ ] Bấm Làm lại rồi Chạy: ván diễn ra y hệt
- [ ] Đổi Seed rồi Chạy: ván diễn ra khác
- [ ] `python run_experiments.py 20` in ra bảng và tạo `results/day2.csv`
- [ ] `pytest` qua hết 28 test

## Vì sao chưa có khói
Khói chỉ có ý nghĩa khi lính không nhìn thấy cả bản đồ. Phần đó thuộc nhóm
"môi trường phức tạp", để chung với ngày 6.

## Cân bằng
Bản đồ `data/map01.txt` được vẽ lại cho thành một cuộc chạy đua: lửa bắt đầu ở đầu
trái dãy nhà trên, nạn nhân ở đầu phải, nên lính phải chạy nhanh hơn lửa.
Tham số đã dò: lan đều 5 lượt một lần, lan ngẫu nhiên 8% / 18% / 2%.
