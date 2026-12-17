# Hướng dẫn chạy đánh giá A/B/C có kiểm soát

Trình chạy batch tạo một kế hoạch bất biến duy nhất dùng chung cho cả ba phương pháp A, B và C. Kế hoạch này cố định danh sách clip, mã hash manifest NITYMED, mã split, revision mã nguồn, seed, nguồn mắt `landmark_ear` và một cấu hình đã phân giải chung. Ba phương pháp chỉ khác nhau ở tín hiệu phụ được khai báo.

Trình chạy từ chối tạo kế hoạch nếu thiếu bất kỳ điều kiện nào sau:

- tất cả clip được chọn trong worklist đã ở trạng thái `reviewed` và thuộc đúng phân vùng yêu cầu;
- đường dẫn giữa video manifest và worklist khớp nhau;
- nguồn mắt là `landmark_ear`;
- đầy đủ các ngưỡng, cửa sổ và cấu hình tín hiệu phụ dùng chung;
- phương pháp C có giá trị tham chiếu tư thế đầu dạng số đã được validation chốt cứng;
- có đủ định danh dữ liệu, split, manifest và mã nguồn.

Mỗi lượt replay đều ép buộc `headless=True`, `mute=True` và backend EAR. Hồ sơ chạy gắn định danh `clip_id` ổn định kèm SHA-256 thực của video nguồn. Các hồ sơ cũ chỉ được nối tiếp nếu khớp toàn bộ `clip_id`, hash, phương pháp, nguồn, backend mắt, trạng thái hoàn thành và chính sách âm thanh; mọi xung đột không tương thích bị từ chối thay vì ghi đè.

Sau T-126/T-139, chạy tập validation trước với một cấu hình đánh giá đóng băng riêng:

```powershell
uv run python scripts/run_video_evaluation.py `
  --manifest data/processed/nitymed/video-manifest.csv `
  --worklist data/processed/nitymed/annotation-worklist.csv `
  --video-root data/raw/nitymed/DSM_Dataset-HDTV720 `
  --output outputs/results/nitymed-validation-v1 `
  --partition validation --split-id nitymed-split-v1 `
  --code-revision <git-commit> --seed 42 `
  --config configs/evaluation-v1.yaml
```

Không dùng nguyên `configs/config.yaml` của bản demo vì tham chiếu góc cúi đầu trong file đó cố tình để `null`, nên phương pháp C có kiểm soát sẽ bị chặn cho tới khi validation chốt một giá trị số.

Khi chú thích và tham số protocol cuối được duyệt, bổ sung các cờ:

```powershell
  --annotations data/processed/nitymed/annotations.csv `
  --early-tolerance 1.0 --late-tolerance 2.0 `
  --bin-seconds 1.0 --positive-fraction 0.5 `
  --reference-label microsleep
```

Các tham số này đã được đóng băng trong Protocol `drowsyalert-video-eval-v1.1`. Trình xuất bảng so sánh sẽ nạp lại toàn bộ hồ sơ đã lập kế hoạch, tính lại cả ba phương pháp trên cùng tập clip và chú thích rồi xuất một JSON so sánh chặt chẽ. Kết quả validation được phép dùng để chọn ngưỡng; kết quả trên tập test held-out tuyệt đối không được dùng để tinh chỉnh.

## Replay offline trên validation và sweep có giới hạn

Khi đã có hồ sơ validation theo kế hoạch, bước replay sẽ tính lại trạng thái mắt, đặc trưng thời gian, ngáp, tư thế đầu và quyết định từ các quan sát từng frame đã lưu. Quá trình này không chạy lại Face Landmarker, không đọc lại video và từ chối mọi phân vùng hoặc chú thích `test`. Cùng bộ hồ sơ, chú thích, protocol và định danh kế hoạch được dùng lại cho mọi cấu hình ứng viên.

```powershell
uv run python scripts/replay_validation_sweep.py `
  --plan outputs/results/nitymed-validation-v1.1/batch-plan.json `
  --annotations data/processed/nitymed/validation-annotations-v1.1.csv `
  --output outputs/results/nitymed-validation-v1.1/sweep.json `
  --early-tolerance 1.0 --late-tolerance 2.0 `
  --bin-seconds 1.0 --positive-fraction 0.5 `
  --reference-label microsleep
```

Lưới tham số khai báo trước thay đổi cửa sổ thời gian, thời gian khởi động tối thiểu (`min_valid_seconds`), độ phủ tối thiểu (`min_coverage`), ngưỡng PERCLOS, thời gian nhắm mắt kéo dài và ngưỡng EAR. Số tổ hợp bị chặn trần ở `350`; các tổ hợp không hợp lệ (như thời gian khởi động lớn hơn cửa sổ) tự động bị bỏ qua. Mỗi cấu hình đầu ra chứa đầy đủ cấu hình đã phân giải, SHA-256 cấu hình, metric từng phương pháp A/B/C và một bản ghi tổng hợp. `T-158` chọn cấu hình từ đầu ra validation này; tuyệt đối không trỏ sweep vào dữ liệu held-out.

## Xuất bảng báo cáo tất định (`T-170`)

Dùng `scripts/export_report_tables.py` (`T-170`) để kết xuất các bảng Markdown và CSV trực tiếp từ các file JSON kết quả CEW, so sánh A/B/C hoặc kết quả sweep validation mà không tính lại quyết định hay tự điền giá trị thiếu:

```powershell
uv run python scripts/export_report_tables.py `
  --cew-metrics outputs/results/eye_cnn-heldout/metrics.json `
  --comparison outputs/results/nitymed-validation-v1.1/pilot-v1.1-comparison.json `
  --sweep outputs/results/nitymed-validation-v1.1/sweep-v1.1.json `
  --min-coverage 0.85 --top-k 5 `
  --output-dir outputs/results/report-tables
```

Thêm `--overwrite` nếu cần ghi đè file bảng đã có. Dùng `--min-coverage` để tái lập bộ lọc xếp hạng validation của Protocol v1.1.
