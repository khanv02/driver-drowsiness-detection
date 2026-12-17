# Bàn giao nhóm Phase 6

Trang này là hướng dẫn nhập cuộc ngắn cho thành viên hỗ trợ phần việc đánh giá thực nghiệm còn lại. Tài liệu này không thay thế protocol đã đóng băng tại [`evaluation-protocol.md`](../research/evaluation-protocol.md).

## Trạng thái hiện tại

Phase 6 chưa hoàn tất. Protocol, kiểm toán NITYMED, split tất định 38 clip, công cụ chú thích, bộ metric, trình chạy batch, trình xuất bảng báo cáo tất định (`T-170`), toàn bộ 12 bản chú thích validation, 36 lượt chạy baseline validation A/B/C đầu tiên, quét replay validation (`T-157`), cấu hình ứng viên [`configs/evaluation-v1.1.yaml`](../../../configs/evaluation-v1.1.yaml) và bước xác minh pilot validation (`T-148`) đều đã hoàn thành.

Thứ tự phụ thuộc còn lại là:

1. `T-158`: chủ dự án rà soát và đóng băng một cấu hình validation (`configs/evaluation-v1.1.yaml`);
2. `T-159`: review mù độc lập 26 clip test held-out mà không xem đầu ra mô hình;
3. `T-139` / `T-024`: kiểm tra tính hợp lệ và xuất manifest chú thích cuối, split, nhãn điều kiện và mã hash;
4. `T-149` / `T-027`: chạy A/B/C trên tập held-out đúng một lần và công bố bảng so sánh đã kiểm toán;
5. `T-170`: xuất bảng báo cáo Markdown và CSV tất định từ tệp JSON so sánh đã lưu.

Chỉ cần review 26 clip test được chọn, không phải toàn bộ 126 video NITYMED. Mọi clip đã chọn đều phải được review kể cả khi không có sự kiện đạt chuẩn nào. Giữ ít clip hơn sẽ đòi hỏi sửa đổi protocol chính thức và làm yếu nghiên cứu.

## Kiểm toán toàn vẹn MP4 tập test held-out (chỉ đọc)

Cuộc kiểm toán chỉ đọc bằng Python trên `data/processed/nitymed/evaluation-worklist-v1.1.csv` và `data/raw/nitymed/DSM_Dataset-HDTV720/` đã xác nhận toàn bộ 26 clip test held-out đều hiện diện và hợp lệ cho phiên review mù của con người (`T-159`), không chạy bất kỳ suy luận hay chấm điểm held-out nào:

- Mã định danh split chuẩn (`evaluation-split-v1.1.csv`): `2e4e0ea7eb2e529ea2db2f692444768a4de91023d9ce29829bcbdab911cbd047` (`12` clip `validation` ở trạng thái `reviewed`, `26` clip `test` ở trạng thái `pending`, `0` clip trùng lặp).
- Mã hash manifest / worklist cục bộ: `video-manifest.csv` (`a041337820fdf8956888667ecbc194fe3907081148062bd8ae9763c6b7883747`), `evaluation-split-v1.1.csv` (`13f0133e0b729a1b45fb480dab32cccea64aabe37154f130005e5ed15ddcf65e`), và `evaluation-worklist-v1.1.csv` (`3dbf0b80eadb6bdfc3c3eb51ede0ac7b63a72942948b53699bb8618975e04378`).
- Số MP4 test gốc hiện diện trên đĩa: `26/26` (`13` microsleep, `13` yawning).
- Khớp SHA-256 với `data/processed/nitymed/video-manifest.csv`: `26/26` (`0` sai khác).
- Giải mã frame 0 qua `cv2.VideoCapture`: `26/26` (`0` lỗi giải mã).
- Thuộc tính media trên cả `26` clip test: độ phân giải `1280x720`, FPS `25.0` (`25.0`–`25.0`), tổng thời lượng `2,011.64 s`.
- Trạng thái review: toàn bộ `26` clip test vẫn giữ `review_status=pending` chờ review mù của con người (`T-159`).

## Bàn giao dữ liệu

Bộ dataset, worklist, lịch review và bản nháp chú thích được cố ý loại khỏi Git. Trước khi bắt đầu `T-159`, nhận các tệp sau từ người phụ trách qua kênh riêng tư được duyệt:

- `data/raw/nitymed/DSM_Dataset-HDTV720/`;
- `data/processed/nitymed/video-manifest.csv`;
- `data/processed/nitymed/evaluation-worklist-v1.1.csv`;
- `data/processed/nitymed/review-schedule-v1.1.csv`;
- bản `evaluation-annotations-draft-v1.1.csv` hiện tại và các bản sao lưu của nó.

Không tải bất kỳ artifact nào trong số đó lên GitHub. Xác nhận mã định danh split là
`2e4e0ea7eb2e529ea2db2f692444768a4de91023d9ce29829bcbdab911cbd047`
và làm việc trên nhánh sạch tách từ `main`. Nếu định danh hoặc danh sách clip không khớp [`evaluation-split-v1.1.md`](../research/evaluation-split-v1.1.md), dừng lại và liên hệ người phụ trách thay vì tự tạo split thay thế.

## Quy trình review độc lập

Người review phải hoàn toàn không biết trước dự đoán của DrowsyAlert, EAR, PERCLOS, MAR, head pose hay cảnh báo trước đó của mô hình. Chạy từng clip bằng lệnh:

```powershell
uv run python scripts/annotate_video_events.py review `
  --root data/raw/nitymed/DSM_Dataset-HDTV720 `
  --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
  --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
  --clip-id P1042756_720
```

Phím điều khiển:

- `Space`: phát hoặc tạm dừng;
- `A` / `D`: tua lùi hoặc tiến 1 giây;
- `2`: bắt đầu / kết thúc một khoảng `microsleep`;
- `3`: bắt đầu / kết thúc một khoảng `yawn`;
- `U`: xóa khoảng vừa ghi gần nhất của clip hiện tại;
- `Q`: lưu và thoát.

Với các clip microsleep, ghi lại một đợt ngủ gật/mất tỉnh táo nhìn thấy trọn vẹn và bỏ qua chớp mắt thông thường hoặc nhắm mắt thoáng qua. Với các clip ngáp (`yawning`), ghi lại lần ngáp rõ ràng hoàn chỉnh và bỏ qua cử động miệng bình thường. Khi mốc bắt đầu hoặc kết thúc chưa rõ, tạm dừng và tua lại; không suy đoán từ tên thư mục phân loại. Một clip hoàn toàn có thể hợp lệ với 0 sự kiện.

Sau mỗi clip, báo lại người phụ trách mã `clip_id` đã xong. Người phụ trách kiểm tra biên thời gian, nhãn, thao tác bấm nhầm quá ngắn và chồng lấn trước khi chuyển `review_status=reviewed`. Không tự ý chuẩn hóa thủ công hay xóa sự kiện của người review khác.

## Các đợt review tập test (`T-159`)

Thực hiện tuần tự từng batch. Thứ tự được sắp xếp xen kẽ các phân loại để dễ phục hồi nếu phiên làm việc bị ngắt giữa chừng.

| Batch | Danh sách Clip ID |
|---|---|
| 1 | `P1042756_720`, `P1042748_720`, `P1042757_720`, `P1042764_720` |
| 2 | `P1042767_720`, `P1042769_720`, `P1042772_720`, `P1042795_720` |
| 3 | `P1042786_720`, `P1042796_720`, `P1042787_720`, `P1042799_720` |
| 4 | `P1042793_720`, `P1043083_720`, `P1043067_720`, `P1043085_720` |
| 5 | `P1043068_720`, `P1043094_720`, `P1043075_720`, `P1043100_720` |
| 6 | `P1043114_720`, `P1043101_720`, `P1043122_720`, `P1043119_720` |
| 7 | `P1043129_720`, `P1043134_720` |

Lệnh PowerShell copy-paste sẵn cho từng batch trong 7 đợt review (nhấn `Q` để lưu và thoát mỗi clip trước khi clip tiếp theo mở):

```powershell
# Batch 1
@("P1042756_720", "P1042748_720", "P1042757_720", "P1042764_720") | ForEach-Object {
  uv run python scripts/annotate_video_events.py review `
    --root data/raw/nitymed/DSM_Dataset-HDTV720 `
    --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
    --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
    --clip-id $_
}

# Batch 2
@("P1042767_720", "P1042769_720", "P1042772_720", "P1042795_720") | ForEach-Object {
  uv run python scripts/annotate_video_events.py review `
    --root data/raw/nitymed/DSM_Dataset-HDTV720 `
    --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
    --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
    --clip-id $_
}

# Batch 3
@("P1042786_720", "P1042796_720", "P1042787_720", "P1042799_720") | ForEach-Object {
  uv run python scripts/annotate_video_events.py review `
    --root data/raw/nitymed/DSM_Dataset-HDTV720 `
    --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
    --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
    --clip-id $_
}

# Batch 4
@("P1042793_720", "P1043083_720", "P1043067_720", "P1043085_720") | ForEach-Object {
  uv run python scripts/annotate_video_events.py review `
    --root data/raw/nitymed/DSM_Dataset-HDTV720 `
    --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
    --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
    --clip-id $_
}

# Batch 5
@("P1043068_720", "P1043094_720", "P1043075_720", "P1043100_720") | ForEach-Object {
  uv run python scripts/annotate_video_events.py review `
    --root data/raw/nitymed/DSM_Dataset-HDTV720 `
    --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
    --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
    --clip-id $_
}

# Batch 6
@("P1043114_720", "P1043101_720", "P1043122_720", "P1043119_720") | ForEach-Object {
  uv run python scripts/annotate_video_events.py review `
    --root data/raw/nitymed/DSM_Dataset-HDTV720 `
    --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
    --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
    --clip-id $_
}

# Batch 7
@("P1043129_720", "P1043134_720") | ForEach-Object {
  uv run python scripts/annotate_video_events.py review `
    --root data/raw/nitymed/DSM_Dataset-HDTV720 `
    --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
    --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
    --clip-id $_
}
```

## Các lệnh Giai đoạn 2 (CHỈ chạy sau khi `T-158` đã đóng băng và `T-159` hoàn tất)

**Không** chạy bất kỳ lệnh Giai đoạn 2 nào trước khi chủ dự án đã đóng băng
[`configs/evaluation-v1.1.yaml`](../../../configs/evaluation-v1.1.yaml) (`T-158`), toàn bộ
26 dòng `test` trong `data/processed/nitymed/evaluation-worklist-v1.1.csv` đã qua kiểm tra
của người phụ trách với `review_status=reviewed` (`T-159`), và người phụ trách sẵn sàng
cho lượt chạy đánh giá held-out duy nhất. Xem thêm
[`annotation-review.md`](../guides/annotation-review.md) và
[`evaluation-execution.md`](../guides/evaluation-execution.md).

1. **Bước 1 (`T-139`) — Kiểm tra hợp lệ và xuất manifest chú thích cuối** (đảm bảo tệp `--output` chưa tồn tại; truyền `--annotation-source`, `--annotator-id`, `--adjudication` và `--confidence` đúng với phiên review):

```powershell
uv run python scripts/annotate_video_events.py export `
  --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
  --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
  --output data/processed/nitymed/evaluation-annotations-v1.1.csv `
  --annotation-source independent_human_review `
  --annotator-id reviewer-1 `
  --adjudication single_reviewer `
  --confidence not_provided
```

2. **Bước 2 (`T-149` / `T-027`) — Chạy đánh giá A/B/C trên tập held-out đúng một lần với `--partition test`** (trên commit sạch cùng cấu hình đã đóng băng `configs/evaluation-v1.1.yaml` và tham số khớp Protocol `drowsyalert-video-eval-v1.1`):

```powershell
$codeRevision = git rev-parse HEAD
uv run python scripts/run_video_evaluation.py `
  --manifest data/processed/nitymed/video-manifest.csv `
  --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
  --video-root data/raw/nitymed/DSM_Dataset-HDTV720 `
  --output outputs/results/nitymed-test-v1.1 `
  --partition test `
  --split-id 2e4e0ea7eb2e529ea2db2f692444768a4de91023d9ce29829bcbdab911cbd047 `
  --code-revision $codeRevision `
  --seed 42 `
  --config configs/evaluation-v1.1.yaml `
  --annotations data/processed/nitymed/evaluation-annotations-v1.1.csv `
  --early-tolerance 1.0 `
  --late-tolerance 2.0 `
  --bin-seconds 1.0 `
  --positive-fraction 0.5 `
  --reference-label microsleep
```

3. **Bước 3 (`T-170`) — Xuất bảng báo cáo Markdown và CSV tất định cho tập held-out** (truyền `--overwrite` nếu ghi đè thư mục đầu ra đã có, và tùy chọn `--sweep` nếu muốn kèm bảng quét validation):

```powershell
uv run python scripts/export_report_tables.py `
  --cew-metrics outputs/results/eye_cnn-heldout/metrics.json `
  --comparison outputs/results/nitymed-test-v1.1/comparison.json `
  --output-dir outputs/results/report-tables-test-v1.1
```

## Checklist nghiệm thu `T-159`

- toàn bộ 26 clip held-out đã được xem độc lập tới hết clip;
- chỉ ghi lại các khoảng microsleep/yawn quan sát thấy theo media time;
- mọi clip đều được đánh dấu `reviewed` rõ ràng, kể cả clip không có sự kiện;
- không sử dụng bất kỳ đầu ra detector nào làm chuẩn tham chiếu;
- bản nháp và worklist được gửi trả qua kênh riêng tư và không bị commit;
- người phụ trách xuất và băm SHA-256 thành công manifest chú thích test cuối;
- chưa có bất kỳ điểm số held-out nào được xem trước khi cấu hình validation được đóng băng.

Các giới hạn quan trọng vẫn giữ nguyên: chưa có ánh xạ người tham gia nên nghiên cứu chỉ tách độc lập theo clip (`clip-disjoint`) chứ chưa tách theo người (`subject-disjoint`), và quy trình nhãn hiện tại dùng một người review trừ khi bổ sung người review độc lập thứ hai.
