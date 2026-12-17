# Quy tắc quyết định phương pháp A

Phương pháp A kết hợp bằng chứng nhắm mắt kéo dài tức thời với cửa sổ PERCLOS đã sẵn sàng. Việc kết hợp tín hiệu phụ của phương pháp B và C kế thừa nền tảng này và được mô tả chi tiết tại [additional-features.md](additional-features.md).

## Thứ tự ưu tiên quyết định

1. Quan sát mắt là `UNKNOWN` -> trả về `UNKNOWN` với lý do `Eyes unavailable`.
2. Dữ liệu thời gian không hợp lệ hoặc không hữu hạn -> trả về `UNKNOWN`.
3. Nhắm mắt liên tục đạt hoặc vượt `closed_seconds` -> trả về `ALERT`, kể cả khi cửa sổ PERCLOS vẫn đang khởi động.
4. Thời lượng hợp lệ hoặc độ phủ chưa đủ -> trả về `UNKNOWN` kèm lý do đang khởi động (`warm-up`).
5. Cửa sổ đã sẵn sàng nhưng không có giá trị PERCLOS hợp lệ -> trả về `UNKNOWN`.
6. PERCLOS đạt hoặc vượt `perclos_threshold` -> trả về `ALERT`.
7. Cửa sổ sẵn sàng, hợp lệ và PERCLOS dưới ngưỡng -> trả về `NORMAL`.

So sánh ngưỡng có tính dấu bằng (`>=`) cho cảnh báo. Bằng chứng thiếu hoặc không hợp lệ không bao giờ được coi là `NORMAL`. Các giá trị mặc định hiện tại chỉ là cấu hình phục vụ đánh giá nghiên cứu, chưa phải ngưỡng an toàn cho tài xế.

## Cấu hình được ghi nhận theo phiên

Mỗi kết quả chạy đều ghi tuần tự hóa các giá trị đã phân giải gồm `closed_seconds`, `window_seconds`, `min_valid_seconds`, `min_coverage`, `max_gap_seconds` và `perclos_threshold` cùng phần cấu hình còn lại. Mỗi dòng CSV từng frame ghi thời gian nhắm mắt, PERCLOS, độ phủ, thời lượng hợp lệ, trạng thái sẵn sàng, trạng thái cảnh báo và lý do.
