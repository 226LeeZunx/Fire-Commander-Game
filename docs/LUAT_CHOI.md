# Luật chơi

## 1. Mục tiêu
Lính cứu hỏa (phe lính) phải cứu hết nạn nhân trước khi lửa bắt tới họ hoặc hết lượt.
Người xem không điều khiển lính: chỉ **đặt lửa**, **chọn chế độ** rồi xem hai bên tự chạy.

## 2. Bản đồ

| Ký tự | Ý nghĩa | Lính đi vào được? | Cháy được? |
|---|---|---|---|
| `#` | Tường | Không | Không |
| `.` | Sàn, đường | Có | Không |
| `W` | Nhà gỗ | Có | Có |
| nâu xám | Nhà đã dỡ làm hầm chắn lửa | Có | Không |
| `F` | Lửa | Không (phải phun tắt trước) | đang cháy |
| `V` | Nạn nhân | Có (bước vào là cứu) | Có |
| `S` | Lính xuất phát | Có | Không |

Mỗi bản đồ có đúng một `S`. Bản đồ mẫu: `data/map01.txt` và `data/map02.txt`.

## 3. Trước khi chạy
- Bấm vào một ô để đặt lửa, bấm lại để xóa.
- Không đặt được lên tường, lính hoặc nạn nhân.
- Sau lượt đầu tiên thì không sửa được lửa, trừ khi bấm **Làm lại**.

## 4. Mỗi lượt
Lính đi trước, rồi lửa lan.

### 4.1 Lính làm đúng một việc

| Việc | Điều kiện | Kết quả |
|---|---|---|
| Đi lên/xuống/trái/phải | Ô đích không phải tường, không cháy | Lính sang ô đó; có nạn nhân thì cứu |
| Phun lên/xuống/trái/phải | Ô đích đang cháy | Ô đó hết cháy |
| Chờ | Luôn được | Không đổi gì |

Phun nước không giới hạn.

### 4.2 Lửa lan
Một ô bắt lửa được nếu nó kề một ô đang cháy **và** nó là nhà gỗ hoặc đang có nạn nhân.
Sàn, đường, tường và nhà đã dỡ không bao giờ cháy. Lính đứng trên nhà gỗ thì có thể bị lửa bắt.

## 5. Kết thúc và điểm
- **Thắng:** cứu hết nạn nhân.
- **Thua:** lửa bắt tới một nạn nhân, hoặc lửa bắt tới ô lính đang đứng, hoặc đã đi 100 lượt.
- **Điểm** = 50 × số người cứu − số lượt − 2 × số ô đang cháy.

## 6. Phe lính

| Chế độ | Cách nghĩ |
|---|---|
| Reflex | 1) Nạn nhân kề bên thì bước tới. 2) Lửa kề bên thì phun. 3) Thường (70%) đi về phía nạn nhân gần nhất. 4) Còn lại đi bừa để khỏi kẹt |
| Ngẫu nhiên | Chọn bừa một việc hợp lệ, dùng làm mốc so sánh |
| BFS | Mở hết ô cách 1 bước, rồi 2 bước... Ra đường ít bước nhất nhưng không nhìn nguy hiểm |
| DFS | Lao sâu một hướng rồi mới quay lại. Mở ít node, đường thường dài |
| DFS trên cây | Như DFS nhưng không nhớ ô đã đi, nên hay quay lại chỗ cũ |
| UCS | Mở node có chi phí đã đi nhỏ nhất. Ra đường rẻ nhất, chịu đi vòng tránh lửa |
| Greedy | Chỉ nhìn heuristic. Mở rất ít node nhưng không chắc tối ưu |
| A* | Chi phí đã đi cộng heuristic. Rẻ như UCS mà mở ít node hơn nhiều |

Lính lập kế hoạch một lần rồi đi theo. Khi lửa bén vào đường đã định thì lập lại.

### Chi phí một bước
Đi một ô mất 1. Bước vào nhà gỗ đang kề lửa mất thêm 4 cho mỗi ngọn lửa kề bên.
Chỉ UCS và A* nhìn chi phí này; BFS, DFS và Greedy thì không.

### Heuristic (chỉ Greedy và A* dùng)

| Heuristic | Nghĩa |
|---|---|
| không dùng | Luôn đoán 0. A* thành đúng UCS |
| Manhattan | Số ô tối thiểu tới nạn nhân gần nhất, bỏ qua tường và lửa. Không đoán quá thật nên A* chắc chắn tối ưu |
| né lửa | Manhattan cộng phạt khi đang đứng cạnh lửa. Đoán quá thật, không chắc tối ưu, đổi lại mở ít node hơn |

## 7. Phe lửa

| Chế độ | Cách lan |
|---|---|
| Đứng yên | Không lan |
| Lan đều | Cứ 5 lượt, mọi ô cháy được cạnh lửa đều bắt lửa, trừ ô ngược gió. Không có may rủi |
| Lan ngẫu nhiên | Mỗi lượt, mỗi ô cháy được cạnh lửa bắt lửa với xác suất 8%, xuôi gió 18%, ngược gió 2% |

Dự kiến ngày 5: thêm chế độ **lửa thông minh**, chọn hướng lan xấu nhất cho lính.

## 8. Hầm chắn lửa
Trước khi ván bắt đầu, đội được dỡ 4 căn nhà thành khoảng trống để chặn lửa.
Người xem chọn cách tìm chỗ dỡ:

| Cách | Nghĩa |
|---|---|
| không dỡ nhà | Giữ nguyên bản đồ |
| Đặt ngẫu nhiên | Bốc bừa 4 căn, làm mốc so sánh |
| Hill-climbing | Leo đồi, có nhảy sang chỗ khác khi kẹt |
| Local beam | Giữ cùng lúc 3 phương án tốt nhất |
| Simulated annealing | Lúc còn nóng thì chịu cả nước xấu để thoát đỉnh địa phương |

Cả bốn cách dùng đúng 80 lần chấm điểm. Chấm điểm bằng cách thả lửa cháy tự do
40 lượt, 6 lần, rồi lấy trung bình `số ô cháy + 50 × số nạn nhân bị lửa bắt`.

## 9. Gió
Một hướng cố định: không gió, lên, xuống, trái hoặc phải.
Ô nằm xuôi gió so với ô đang cháy thì dễ bắt lửa hơn, ô ngược gió thì khó hơn.

## 10. Seed
Mọi may rủi đi qua một bộ sinh số ngẫu nhiên có seed. Cùng seed, cùng chế độ, cùng vị trí lửa
thì ván chạy lại giống hệt. Đổi seed để xem một ván khác.
