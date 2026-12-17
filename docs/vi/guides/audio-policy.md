# Chính sách cảnh báo âm thanh

Âm thanh là tác dụng phụ hiển thị khi chạy trực tiếp. Trạng thái phát hiện và quyết định cảnh báo không phụ thuộc vào việc có loa hay phát âm thanh thành công hay không.

- Khi chuyển sang `ALERT` trực tiếp lần đầu, hệ thống yêu cầu phát âm thanh bất đồng bộ ngay lập tức.
- Khi cảnh báo kéo dài liên tục, âm thanh chỉ được phát lại sau khi đã hết `cooldown_seconds`.
- Khi trở về `NORMAL` hoặc `UNKNOWN`, âm thanh đang phát sẽ dừng lại.
- Nếu có cảnh báo mới trong thời gian cooldown hiện hành, màn hình vẫn hiển thị cảnh báo nhưng không phát âm thanh sớm.
- `--mute` tắt phát âm thanh mà không làm thay đổi hành vi mắt, cửa sổ thời gian hay quyết định cảnh báo.
- Khi chạy lại video ghi sẵn (replay), âm thanh mặc định luôn tắt để thí nghiệm không phát tiếng.
- Thiếu file âm thanh hoặc lỗi phát/dừng âm thanh được ghi lại trong metadata và không làm thay đổi quyết định.

Mỗi tóm tắt phiên chạy đều ghi nhận việc âm thanh có được bật và sẵn sàng hay không, chính sách live/muted/replay, số lần phát và lỗi, giá trị cooldown, tên file âm thanh và lỗi gần nhất. Đầu ra loa thực tế vẫn yêu cầu bước kiểm tra phần cứng thủ công của Phase 4.
