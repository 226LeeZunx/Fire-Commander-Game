# Ngày 1: cách chạy và kiểm tra

## Chạy (trong thư mục dự án)

    pip install pygame pytest
    python -m fire_commander
    pytest

Luật chơi: xem [LUAT_CHOI.md](LUAT_CHOI.md).

## Danh sách kiểm tra
- [ ] Mở được cửa sổ, thấy bản đồ và bảng nút bên phải
- [ ] Bấm vào ô trống đặt được lửa, bấm lại thì xóa
- [ ] "Chạy" làm lính tự đi; "Từng bước" đi đúng 1 lượt
- [ ] Mỗi lượt có dòng giải thích luật nào được dùng
- [ ] Đổi phe lính sang "Ngẫu nhiên" và thấy nó kém hơn Reflex
- [ ] "Làm lại" rồi chạy: ván diễn ra y hệt
- [ ] `pytest` qua hết

## Thứ tự đọc code (fire_commander)
1. `model/state.py`, `model/action.py`
2. `controller/rules.py`
3. `controller/agents.py`
4. `controller/session.py`
5. `view/app.py`
