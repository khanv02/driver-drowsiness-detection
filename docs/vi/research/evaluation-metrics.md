# Metric đánh giá theo thời gian

**Trạng thái:** Triển khai tham số hóa đã xác minh; Protocol `drowsyalert-video-eval-v1.1` đã duyệt ngày 2026-10-26; đã chạy chấm điểm trên validation; chấm điểm tập test held-out vẫn đang chờ.

`drowsyalert.experiments.metrics` cung cấp các hàm gốc độc lập dữ liệu cho Protocol v1 đã đóng băng ở Phase 6. Các hàm này cố ý không đặt giá trị dung sai mặc định: caller bắt buộc phải truyền biên sớm/trễ đã duyệt để xuất xứ phiên chạy luôn rõ ràng.

## Khớp sự kiện

Sự kiện tham chiếu và các đợt cảnh báo dự đoán đều có ID ổn định, `clip_id` và khoảng media time hữu hạn. Quá trình khớp duyệt tuần tự các sự kiện tham chiếu theo thời gian trong từng clip và gán cho lần khởi phát cảnh báo chưa ghép sớm nhất nằm trong cửa sổ `[bắt đầu tham chiếu - dung sai sớm, kết thúc tham chiếu + dung sai trễ]` (tính cả biên). Mỗi sự kiện tham chiếu và mỗi đợt cảnh báo chỉ được dùng tối đa một lần. Cảnh báo bắt đầu trước biên sớm vẫn bị tính là báo động giả ngay cả khi khoảng của nó sau đó trùm lên sự kiện.

Kết quả giữ nguyên danh sách ID đã khớp, ID tham chiếu bị bỏ sót, ID cảnh báo báo giả và độ trễ khởi phát có dấu. Giá trị âm là phát hiện sớm và không bị cắt về 0. Sự kiện bị bỏ sót không có giá trị độ trễ số.

## Bảng tổng hợp

- Metric sự kiện: `TP`, `FP`, `FN`, `Precision`, `Recall` và `F1`.
- Báo động giả: số cảnh báo chưa khớp chia cho tổng **giờ quan sát hợp lệ**.
- Độ trễ: danh sách giá trị khớp thô cùng số lượng phát hiện/bỏ sót, trung bình, trung vị, độ lệch chuẩn tổng thể, min/max và phân vị `25th`/`75th` nội suy tuyến tính.
- Độ phủ (`coverage`): số giây hợp lệ của clip (`eligible`), giây hợp lệ (`valid`), giây `UNKNOWN`, tỷ lệ độ phủ, số giờ eligible và số giờ valid.

Phép chia cho 0 trả về `null`/`None` chứ không bịa số 0. Khi cả tham chiếu và cảnh báo đều tồn tại nhưng không cặp nào khớp, `Precision`, `Recall` và `F1` bằng `0.0` hợp lệ. Khoảng sai/trùng, dung sai âm/không hữu hạn, thời lượng âm và tổng độ phủ vô lý đều bị từ chối.

Các hàm này không tự đọc video, chọn ngưỡng, định nghĩa nhãn chuẩn hay tự suy luận kết luận nghiên cứu. Tích hợp phải chứng minh cùng một danh sách clip duyệt, mặt nạ hợp lệ, nhãn, dung sai `-1/+2s` đóng băng và mẫu số được truyền cho A/B/C.

## Đợt cảnh báo và System Accuracy

Trạng thái từng frame được chuyển thành các khoảng nửa mở theo media time dùng trạng thái của mẫu trước đó. Chuyển từ `ALERT` sang `NORMAL` hoặc `UNKNOWN` kết thúc một đợt cảnh báo; các frame `ALERT` liên tiếp tạo thành một đợt duy nhất. Khoảng thời gian trước mẫu trạng thái đầu tiên mặc định là `UNKNOWN`. Mốc thời gian mẫu phải hữu hạn, tăng chặt và nằm trong độ dài clip.

System Accuracy chia mỗi dòng thời gian clip công bố thành các ô cố định theo tham số truyền vào. Mức chiếm dụng sự kiện tham chiếu và thời lượng trạng thái dự đoán dùng tham số tỷ lệ dương tính tường minh (`positive_fraction`). Nếu cả `ALERT` và `NORMAL` cùng đạt tỷ lệ này trong một ô, ô đó bị gán bảo thủ là `UNKNOWN` thay vì âm thầm chọn một bên.

Primary System Accuracy là `correct_bins / all_bins`: ô `UNKNOWN` vẫn nằm ở mẫu số `all_bins` và không bao giờ được tính là bình thường đúng. Observed-only Accuracy và coverage được báo cáo tách riêng để chẩn đoán. `TP`/`TN`/`FP`/`FN` phủ các dự đoán quan sát được, còn `unknown_bins` giữ nguyên bằng chứng bị đình chỉ. Có thể tính gộp theo từng giá trị điều kiện công bố; nhãn thiếu tạo nhóm `unknown` riêng.

Protocol v1 đóng băng ô rộng `1.0 giây` với bước nhảy `1.0 giây` để các ô liền kề không chồng lấn. Ngưỡng chiếm dụng trong ô là `0.50` thời lượng hợp lệ của ô cho cả sự kiện tham chiếu lẫn trạng thái dự đoán (đây không phải bước nhảy). Mã metric vẫn buộc caller truyền đủ kích thước ô và tỷ lệ để mọi bản ghi chạy chứng minh đúng tham số protocol đã dùng.

## Trình đánh giá bản ghi chạy

`drowsyalert.experiments.evaluation` nối file chú thích chặt chẽ với các bản ghi chạy headless hoàn tất theo `clip_id`. Bộ đánh giá kiểm tra tập clip chạy phải khớp chính xác tập công bố và mã phương pháp khớp phương pháp yêu cầu; suy xuất các đợt cảnh báo từ chuyển đổi trạng thái theo media time rồi báo cáo riêng phần khớp sự kiện, độ trễ có dấu, System Accuracy theo ô cố định, độ phủ `valid`/`unknown`, lý do mất quan sát, thống kê điều kiện và thời gian xử lý. Các bản ghi chưa hoàn tất, thiếu clip, rỗng frame, âm thời gian xử lý hoặc chứa chú thích ngoài tập đều bị từ chối.

Trình đánh giá nhận đối tượng protocol gồm nhãn tham chiếu, dung sai sớm/trễ, kích thước ô và tỷ lệ dương tính; không tự ý quyết định hành vi NITYMED nào là đích chính. Kết quả có thể xuất ra JSON chặt và từ chối giá trị không hữu hạn.
