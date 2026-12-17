# Quy ước hồ sơ thí nghiệm

DrowsyAlert hỗ trợ xuất hai loại artifact cục bộ bổ sung cho nhau:

- `--log <path.csv>` ghi bảng các trường bằng chứng từng frame ổn định phục vụ kiểm tra.
- `--record <path.json>` ghi metadata phiên chạy có phiên bản schema kèm cùng bản ghi vô hướng từng frame. Tuyệt đối không lưu pixel ảnh hay vùng cắt mắt.

Cả hai đường dẫn đều là đầu ra sinh tự động nằm dưới `outputs/` và được Git bỏ qua. Tệp thí nghiệm chỉ tạo mới và từ chối ghi đè âm thầm lên hồ sơ JSON đã có.

## Ví dụ lệnh chạy

```powershell
uv run drowsyalert --video <permitted-clip.mp4> --headless --mute `
  --method perclos-yawn `
  --dataset-id <dataset-version> --split-id <split-manifest-id> `
  --seed 42 --code-revision <git-commit> `
  --log outputs/logs/clip-001.csv `
  --record outputs/results/clip-001.json
```

Hồ sơ JSON chứa các nhóm thông tin sau:

- phiên bản schema, mã `run_id` tất định, thời điểm tạo UTC, trạng thái hoàn thành/lỗi;
- revision mã nguồn/gói và môi trường chạy không chứa thông tin định danh cá nhân;
- `dataset_id`, `split_id`, định danh nguồn an toàn quyền riêng tư và SHA-256 nội dung video;
- định danh phương pháp A/B/C, cấu hình dùng chung, tín hiệu phụ kích hoạt và cấu hình tín hiệu phụ;
- mã băm `config_sha256` và toàn bộ cấu hình đã phân giải;
- nguồn mắt, ngưỡng, hash checkpoint tùy chọn và tên file mô hình khuôn mặt;
- random `seed` và chính sách/trạng thái âm thanh cuối cùng;
- các quan sát vô hướng từng frame, bằng chứng thời gian/tín hiệu phụ, quyết định và thời gian xử lý;
- tổng số frame, wall time và thông lượng xử lý đo được (`fps`).

`run_id` là mã băm của thời điểm tạo và các định danh khoa học đã khai báo: cùng đầu vào và thời điểm tạo sẽ sinh cùng `run_id`; đổi cấu hình hoặc định danh sẽ đổi `run_id`. Khi chạy demo nhanh không truyền `dataset_id`, `split_id` hoặc `code_revision`, hồ sơ đặt `provenance_complete: false` và liệt kê các trường thiếu; các phiên đó không được dùng làm bằng chứng nghiên cứu hoàn chỉnh.

Hồ sơ từ camera dùng định danh phi cá nhân `camera:<index>`. Hồ sơ từ video dùng định danh dẫn xuất từ hash nội dung và SHA-256 đầy đủ thay vì lộ tên file cục bộ hay đường dẫn tuyệt đối. Không được đưa ảnh thô, tên người tham gia hay đường dẫn cục bộ vào hồ sơ; manifest lưu riêng theo chính sách dữ liệu riêng tư sẽ ánh xạ hash nội dung sang `clip_id` hợp lệ.

Nếu xử lý lỗi sau khi tạo hồ sơ, trạng thái JSON ghi `error`, giữ nguyên các frame vô hướng đã xong và ghi lại loại/nội dung ngoại lệ; tuyệt đối không gắn nhãn hoàn thành.
