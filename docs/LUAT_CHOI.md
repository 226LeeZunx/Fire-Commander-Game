# Luật chơi

## 1. Mục tiêu
Lính cứu hỏa (phe lính) phải cứu hết nạn nhân trước khi hết lượt. Người xem không điều khiển lính:
chỉ **đặt lửa**, **chọn chế độ** rồi xem hai bên tự chạy.

## 2. Bản đồ

| Ký tự | Ý nghĩa | Lính đi vào được? |
|---|---|---|
| `#` | Tường | Không |
| `.` | Sàn | Có |
| `W` | Nhà gỗ | Có |
| `F` | Lửa | Không (phải phun tắt trước) |
| `V` | Nạn nhân | Có (bước vào là cứu) |
| `S` | Lính xuất phát | Có |

Mỗi bản đồ có đúng một `S`. Bản đồ mẫu: `data/map01.txt`.

## 3. Trước khi chạy
- Bấm vào một ô để đặt lửa, bấm lại để xóa.
- Không đặt được lên tường, lính hoặc nạn nhân.
- Sau lượt đầu tiên thì không sửa được lửa, trừ khi bấm **Làm lại**.

## 4. Mỗi lượt
Lính làm đúng **một** việc:

| Việc | Điều kiện | Kết quả |
|---|---|---|
| Đi lên/xuống/trái/phải | Ô đích không phải tường, không cháy | Lính sang ô đó; có nạn nhân thì cứu |
| Phun lên/xuống/trái/phải | Ô đích đang cháy | Ô đó hết cháy |
| Chờ | Luôn được | Không đổi gì |

Phun nước không giới hạn.

## 5. Kết thúc và điểm
- **Thắng:** không còn nạn nhân.
- **Thua:** đã đi 100 lượt mà vẫn còn nạn nhân.
- **Điểm** = 50 x số người cứu được - số lượt.

## 6. Phe lính

| Chế độ | Cách nghĩ |
|---|---|
| Reflex | 1) Nạn nhân kề bên thì bước tới. 2) Lửa kề bên thì phun. 3) Thường (70%) đi về phía nạn nhân gần nhất. 4) Còn lại đi bừa để khỏi kẹt |
| Ngẫu nhiên | Chọn bừa một việc hợp lệ, dùng làm mốc so sánh |

## 7. Phe lửa

| Chế độ | Trạng thái |
|---|---|
| Đứng yên: lửa không lan | Đã có |
| Lan tất định, lan ngẫu nhiên | Dự kiến ngày 2 |
| Lửa thông minh (chọn hướng lan xấu nhất cho lính) | Dự kiến ngày 5 |

### Đề xuất luật lan cho ngày 2 (chưa làm, bạn duyệt trước)
- Cứ 3 lượt, lửa lan sang ô **nhà gỗ** kề bên.
- Sàn và tường không bắt lửa.
- Lửa lan tới nạn nhân hoặc lính thì thua.
