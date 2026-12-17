# Tính năng nghiên cứu bổ sung (Phương pháp B và C)

Phương pháp B và phương pháp C bổ sung đúng một tín hiệu landmark phụ vào cùng nền tảng PERCLOS của phương pháp A. Các giá trị số hiện tại trong `configs/config.yaml` là mặc định khởi tạo cho triển khai; chúng không phải ngưỡng an toàn đã được kiểm chứng và phải được chọn trên dữ liệu train/validation rồi đóng băng trước khi đánh giá trên tập held-out.

## Phương pháp B: PERCLOS kết hợp ngáp

Chỉ số mở miệng Mouth Aspect Ratio (MAR) dùng các cặp landmark MediaPipe `61/291` cho chiều rộng miệng và `82/87` cộng `312/317` cho hai khoảng mở dọc. Quan sát miệng chỉ hợp lệ khi đủ các điểm này, có tọa độ hữu hạn và chiều rộng không suy biến.

Một ứng viên ngáp bắt đầu khi MAR hợp lệ lớn hơn hoặc bằng `yawn_threshold`, và trở thành một sự kiện ngáp hoàn chỉnh sau khi miệng tiếp tục mở hợp lệ liên tục ít nhất `yawn_seconds` (tính cả dấu bằng). Cùng một lần mở miệng liên tục không thể sinh thêm sự kiện thứ hai cho tới khi có quan sát hợp lệ dưới ngưỡng đóng lại. Quan sát thiếu/không hợp lệ hoặc khoảng trống thời gian dài hơn `max_gap_seconds` sẽ đặt lại ứng viên mà không tạo sự kiện. Các sự kiện đã hoàn thành được giữ trong cửa sổ trượt `window_seconds`, và nhánh phụ của phương pháp B yêu cầu ít nhất `yawn_count` sự kiện.

Hồ sơ chạy ghi tách biệt số sự kiện ngáp trong cửa sổ, MAR hiện tại, cờ vừa hoàn thành sự kiện, thời lượng ứng viên liên tục, tính hợp lệ của tín hiệu và lý do không khả dụng. Phương pháp A và phương pháp C không tính hoặc tiêu thụ tín hiệu ngáp này.

## Giới hạn nghiên cứu của MAR

MAR có thể bị kích hoạt bởi việc nói chuyện, biểu cảm khuôn mặt, góc đặt camera hoặc nhiễu landmark. Vì vậy một sự kiện ngáp chỉ là chỉ báo hình học theo cấu hình, không phải bằng chứng sinh lý của cơn buồn ngủ. Ngưỡng và thời lượng cần được chọn trên tập validation trước mọi kết luận so sánh.

## Phương pháp C: PERCLOS kết hợp tư thế đầu tương đối

Ước lượng tư thế đầu dùng bài toán Perspective-n-Point 6 điểm (`solvePnP`). Theo quy ước triển khai này, độ lệch pitch dương biểu thị trạng thái cúi đầu. Bằng chứng ghi nhận bộ `(pitch, yaw, roll)` tương đối, tính hợp lệ, thời gian cúi đầu liên tục, cờ boolean vượt thời gian cúi đầu, góc tham chiếu `reference_pitch` và lý do không khả dụng.

`head_pose_reference_degrees` có thể cung cấp một góc pitch tham chiếu cố định. Thí nghiệm có kiểm soát bắt buộc phải dùng và ghi lại một giá trị tham chiếu số do protocol validation đã duyệt quy định. Khi cấu hình để `null`, chế độ chạy live/demo tự động lấy giá trị pitch hợp lệ đầu tiên làm gốc tham chiếu và ghi nhận việc tự động lấy gốc đó vào bằng chứng. Chế độ tự động này tiện cho demo nhưng không được coi là tư thế trung tính đã kiểm chứng hoặc âm thầm dùng để tinh chỉnh trên tập test held-out.

Pitch tương đối lớn hơn hoặc bằng `head_down_degrees` sẽ bắt đầu một ứng viên. Chỉ báo trở thành `True` khi có bằng chứng hợp lệ liên tục tối thiểu `head_down_seconds` (tính cả dấu bằng ở hai đầu). Mẫu dưới ngưỡng, tư thế không hợp lệ, mất khuôn mặt hoặc khoảng trống vượt `max_gap_seconds` đều đặt lại bộ đếm thời gian. Mốc tham chiếu được giữ cố định trong suốt phiên chạy.

Tư thế đầu suy từ mô hình landmark đơn ống kính phụ thuộc vào hình học camera và không phải phép đo vật lý trực tiếp của sự mệt mỏi. Các ngưỡng và quy trình lấy gốc của phương pháp C phải được xác nhận trên validation trước khi so sánh nghiên cứu.

## Ma trận phương pháp có kiểm soát

| ID | Tham số CLI | Bằng chứng dùng chung | Bằng chứng bổ sung |
| --- | --- | --- | --- |
| A | `perclos` | Nguồn mắt, nhắm mắt kéo dài, cửa sổ/độ sẵn sàng PERCLOS và ngưỡng chính | Không; bỏ qua tín hiệu phụ |
| B | `perclos-yawn` | Giữ nguyên cấu hình phương pháp A | Số sự kiện ngáp hợp lệ trong vùng PERCLOS kết hợp |
| C | `perclos-head-pose` | Giữ nguyên cấu hình phương pháp A | Bằng chứng cúi đầu tương đối hợp lệ kéo dài trong vùng PERCLOS kết hợp |

Cả ba phương pháp cùng kích hoạt `ALERT` theo quy tắc nhắm mắt kéo dài hoặc vượt ngưỡng PERCLOS chính. Trong khoảng từ `combined_perclos_threshold` đến dưới `perclos_threshold`, B hoặc C yêu cầu tín hiệu phụ tương ứng phải hợp lệ. Nếu tín hiệu phụ bắt buộc này không khả dụng, quyết định phải là `UNKNOWN`, không phải `NORMAL`. Khi dưới `combined_perclos_threshold`, tín hiệu phụ không khả dụng không làm hỏng quyết định `NORMAL` nền. Mỗi kết quả chạy ghi rõ mã phương pháp, nguồn mắt, cấu hình chung, tên tín hiệu phụ và cấu hình đã phân giải của tín hiệu phụ đó. File CSV từng frame chỉ ghi danh tính phương pháp đang chạy kèm trạng thái hợp lệ của cả hai tín hiệu phụ để dễ kiểm toán dữ liệu thiếu.
