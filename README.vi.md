# DrowsyAlert

> Prototype nghiên cứu phát hiện dấu hiệu buồn ngủ tài xế dựa trên CNN
> [English](README.md) | **Tiếng Việt**

## Giới thiệu

DrowsyAlert là công cụ nghiên cứu thử nghiệm phát hiện dấu hiệu buồn ngủ qua webcam cục bộ hoặc video có timestamp. Hệ thống theo dõi trạng thái mắt bằng EAR (mặc định) hoặc bộ phân loại EyeCNN tùy chọn, tính PERCLOS theo thời gian thực và thời lượng nhắm mắt kéo dài (giữ `UNKNOWN` khi mất quan sát), đồng thời hỗ trợ so sánh `perclos` (A), `perclos-yawn` (B), `perclos-head-pose` (C) và chế độ thử nghiệm gộp đa tín hiệu thích nghi `fusion` (D; A/B/C vẫn là bộ đối chứng held-out đã đóng băng).

Đây **không phải** thiết bị an toàn được chứng nhận hay công cụ chẩn đoán y tế. Trên tập test CEW (`728` ảnh), EyeCNN đạt Accuracy `0.907967` (`0.907904` macro F1) cho bài toán phân loại ảnh mắt tĩnh. Trên tập test held-out NITYMED 26 clip theo Protocol v1.2 (`ai_visual_blind_review`, `clip-disjoint`), Primary System Accuracy đạt `0.7476` (A), `0.7209` (B) và `0.7472` (C) ở độ phủ `0.8525` — thấp hơn mục tiêu `>= 0.90` trên video.

## Cài đặt và chạy nhanh

Yêu cầu Python 3.12 (`>=3.12,<3.15`) và [uv](https://docs.astral.sh/uv/). Chạy từ thư mục gốc dự án:

```powershell
uv sync
uv run drowsyalert --download-model
uv run drowsyalert --camera 0 --eye-backend ear
```

Chạy với CNN, video headless và chọn phương pháp:

```powershell
uv sync --extra cnn
uv run drowsyalert --camera 0 --eye-backend cnn --checkpoint models/checkpoints/eye_cnn.pt
uv run drowsyalert --video path/to/video.mp4 --headless --method perclos-yawn --log outputs/logs/run.csv
```

- **Trạng thái live:** `NORMAL` (cửa sổ đủ dữ liệu, dưới ngưỡng), `ALERT` (nhắm mắt kéo dài hoặc vượt ngưỡng PERCLOS/tín hiệu phụ), `UNKNOWN` (mất mặt/mắt, dự đoán không chắc chắn, timestamp lỗi hoặc đang khởi động — không coi là `NORMAL`).
- **Điều khiển:** Nhấn `Q` hoặc `Esc` để thoát; nhấn `R` để reset cảnh báo và hiệu chuẩn lại mốc trong cửa sổ live (cảnh báo live cũng tự hồi phục về `NORMAL` sau 2 s mở mắt liên tục không gục đầu); thêm `--mute` để tắt âm thanh Windows mà không ảnh hưởng quyết định.
- **Cấu hình:** Xem [`configs/config.yaml`](configs/config.yaml) (giá trị khởi tạo) và [`configs/evaluation-v1.1.yaml`](configs/evaluation-v1.1.yaml) (cấu hình NITYMED `T-158` đã đóng băng).

## Huấn luyện và kiểm thử

Tải thủ công bộ ảnh CEW theo điều khoản nghiên cứu phi thương mại và giải nén vào `data/raw/cew/`. Xem [hướng dẫn huấn luyện](docs/vi/guides/training.md) để nắm đầy đủ quy trình và kiểm tra nguồn gốc dữ liệu.

```powershell
uv sync --extra train
uv run python scripts/prepare_dataset.py --input data/raw/cew/dataset_B_Eye_Images --output data/processed --dataset-name CEW --source-url "https://parnec.nuaa.edu.cn/_upload/tpl/02/db/731/template731/pages/xtan/ClosedEyeDatabases.html" --group-strategy cew-paired-eyes --seed 42
uv run python scripts/train_model.py --manifest data/processed/manifest.csv --checkpoint models/checkpoints/eye_cnn.pt --output outputs/results/eye_cnn-training
uv run ruff check src scripts demo tests
uv run python -m pytest -p no:cacheprovider -q
```

*(Trên Windows, dùng `uv run python -m pytest -p no:cacheprovider` nếu `uv run pytest` gặp lỗi trampoline.)*

## Trạng thái dự án

| Phase | Mốc | Trạng thái | Bằng chứng chính / Điểm đang chờ |
|---|---|---|---|
| 1. Nền tảng | G1 | Hoàn thành | Cấu trúc repo, kiểm tra cấu hình và quy tắc Git riêng tư |
| 2. Landmark & PERCLOS | G2 | Hoàn thành | Pipeline webcam/video theo timestamp, giữ `UNKNOWN`, replay headless |
| 3. CNN phân loại mắt | G3 | Hoàn thành | Tập test CEW (`728` ảnh): **0.907967** Accuracy, **0.907904** macro F1 |
| 4. Cảnh báo thời gian thực | G4 | Chờ phần cứng | Phần mềm và smoke test 5 frame tắt tiếng đạt; test webcam/loa thật (`T-018`) kẹt do hỏng camera laptop |
| 5. Tính năng nghiên cứu | G5 | Hoàn thành | Tách biệt A/B/C (`perclos-yawn`, `perclos-head-pose`), xuất log JSON/CSV |
| 6. Đánh giá trên video | G6 | Hoàn thành (v1.2) | Đóng băng [`configs/evaluation-v1.1.yaml`](configs/evaluation-v1.1.yaml) (`T-158`), chú thích AI mù (`T-159`/`T-139`), held-out A/B/C (`T-149`: `0.7476` A / `0.7209` B / `0.7472` C sysAcc; [kết quả](docs/vi/research/heldout-evaluation-v1.2.md)) |
| 7. Bàn giao & xuất bảng | G7 | Đang hoàn tất | `255` test, Ruff, `uv build` (`T-165`), truy vết (`T-167`), tài liệu (`T-168`–`T-171`) và `report-tables-v1.2/` xong; chờ báo cáo 35–45 trang & slide (`T-031`) |

## Cấu trúc và tài liệu

```text
configs/                Cấu hình YAML chạy ứng dụng và đánh giá đã đóng băng
demo/                   Entry point demo (demo/app.py)
docs/                   Thư mục tài liệu song ngữ (en/, vi/)
scripts/                Script chuẩn bị dữ liệu, train, sweep, đánh giá, xuất bảng
src/drowsyalert/        detection/, features/, models/, pipeline/, experiments/, utils/, assets/
tests/                  Bộ kiểm thử tự động (27 file, 255 test)
data/, models/, outputs/, specs/   Dữ liệu, trọng số, kết quả và Spec Kit cục bộ (đã gitignore)
```

Tra cứu hướng dẫn, kết quả nghiên cứu và hồ sơ xác minh tại [mục lục tài liệu](docs/README.md). Khung hình webcam được xử lý cục bộ và không lưu mặc định; thu thập video tình nguyện viên chỉ thực hiện khi có chấp thuận đạo đức và đồng thuận bằng văn bản.

## Nhóm thực hiện

| Thành viên | Vai trò | Nhiệm vụ chính |
|---|---|---|
| Huỳnh Vĩnh Lợi | Trưởng nhóm | Định hướng nghiên cứu, phạm vi, theo dõi tiến độ và rà soát đề tài |
| Cao Thanh Hùng | Thư ký | Ghi biên bản, quyết định, quản lý tài liệu và nhật ký tiến độ |
| Phạm Nguyễn Phúc Khang | Developer | Quản lý repo, tích hợp pipeline/demo, duy trì cấu hình chạy |
| Dương Công Khoa | Kiểm thử & dữ liệu | Kiểm thử, ghi lỗi, quản lý nguồn/giấy phép dataset và chống split leakage |
