# Nhật ký hoạt động DrowsyAlert

Đây là nhật ký tài liệu dự án ghi lại các artifact đã rà soát và thay đổi trong repository. Đây không phải lịch sử duyệt web cá nhân hay ghi chép hoạt động ngoài kho mã này.

## 2026-12-18 - Đánh giá held-out NITYMED v1.2, xuất bảng Phase 7 và đồng bộ tài liệu sau G6

**Đã rà soát**

- `configs/evaluation-v1.1.yaml` (đầu tệp đã đóng băng), `outputs/results/nitymed-test-v1.2/comparison.json`, `outputs/results/report-tables-v1.2/*`
- `docs/{en,vi}/research/evaluation-protocol.md`, `docs/{en,vi}/research/heldout-evaluation-v1.2.md`, `docs/{en,vi}/project/{verification,requirement-coverage}.md`, `README.md`, `README.vi.md`

**Thay đổi ghi nhận**

- Chủ dự án đóng băng `configs/evaluation-v1.1.yaml` ngày 2026-12-18 (`T-158`, `cfg-2968adb87a17c8fd`, SHA-256 tệp `4b945e494cf544f0af31d047603d88519b3bd823726e0193f4b30eff65a845ba`) và phê duyệt Sửa đổi Protocol v1.2 (`drowsyalert-video-eval-v1.2`) công bố phương án `ai_visual_blind_review` (`adjudication="not_applicable"`, mù hoàn toàn với đầu ra detector — không phải review độc lập của con người) cho 26 clip test held-out trong khi 12 clip validation giữ `independent_human_review` (`single_reviewer`).
- Hoàn tất chú thích (`T-159`/`T-139`/`T-024`) cho 26 clip held-out (`159` sự kiện trên `25/26` clip: `108` `microsleep`, `51` `yawn`; `test-annotations-v1.2-ai-blind.csv` SHA-256 `fa6860b70d639f00aae34baeae64a54a44e29d8c92b428dea7d62e7efd43b77f`) và chạy đối chiếu A/B/C một chiều trên held-out (`T-149`/`T-027`, `78/78` lượt chạy, `0` lỗi, `comparison.json` SHA-256 `93d47c451d2d300c5471a128c3ca6d83b0cdbf614e79b882e3790a6a7038f5a5`): primary system Accuracy đạt `0.7476` (A), `0.7209` (B), `0.7472` (C) ở coverage `0.8525` (`8.40`/`14.70`/`16.79` FA/giờ hợp lệ, độ trễ TB `1.624 s` cho A/B và `1.524 s` cho C).
- Xuất các bảng báo cáo (`T-170`) vào `outputs/results/report-tables-v1.2/`, thêm `heldout-evaluation-v1.2.md` song ngữ, đối soát `evaluation-protocol.md`, `verification.md`, `requirement-coverage.md` (`T-167`), `README.md`, `README.vi.md` (`T-168`/`T-169`) và cập nhật chỉ mục task lên `177` mã task, `175` hoàn thành, `2` còn mở (`T-018` hỏng phần cứng webcam và `T-031` báo cáo 35–45 trang + slide).

**Trạng thái xác minh**

- `uv run ruff check src scripts demo tests` đạt (`All checks passed!`).
- `.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q` đạt `244` test (`35.57s`).
- `uv build` tạo sạch `dist/drowsyalert-0.2.0.tar.gz` và `dist/drowsyalert-0.2.0-py3-none-any.whl` (`T-165`).
- `T-018` (phần cứng) và `T-031` (báo cáo/slide) vẫn giữ trạng thái mở trung thực.

## 2026-12-17 - Quét validation Phase 6, chuẩn bị Phase 7, dọn dẹp và đồng bộ tài liệu song ngữ

**Đã rà soát**

- `configs/evaluation-v1.1.yaml`, `src/drowsyalert/experiments/export.py`, `scripts/export_report_tables.py`
- `docs/vi/research/validation-evaluation-v1.1.md`, `docs/vi/project/requirement-coverage.md` và toàn bộ các cặp file `README`/`docs/` EN/VI

**Thay đổi ghi nhận**

- Hoàn thành quét replay 288 cấu hình trên validation (ứng viên `T-157`/`T-158`: `configs/evaluation-v1.1.yaml`, `cfg-fdfceb765c2df9b0`) và xác minh pilot validation tất định (`T-148`: `coverage=0.8602`, `sys_acc=0.4714` cho A/C và `0.4555` cho B, `latency=1.608 s`).
- Bổ sung bộ xuất bảng báo cáo tất định (`T-170`: `experiments/export.py`, `scripts/export_report_tables.py`, `tests/test_result_export.py`) và ma trận truy vết yêu cầu song ngữ (`T-166`: `requirement-coverage.md`).
- Dọn các file không còn dùng (`LICENSE`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `SECURITY.md`, `requirements.txt`, `notebooks/`, `demo/assets/`, `docs/en/reference/`, `docs/*/archive/`), đưa `/specs/` vào `.gitignore`, xóa các bản trùng lặp task bên VI và đồng bộ toàn bộ tài liệu EN/VI cùng `README.md`/`README.vi.md` bản rút gọn.
- Cập nhật bảng trạng thái task EN/VI lên `177` mã task, `161` hoàn thành và `16` còn mở (đánh dấu xong `T-148`, `T-166`, `T-170`; giữ mở đóng băng `T-158`, `T-159`, `T-139` test cuối, `T-149`, kiểm tra phần cứng webcam `T-018` và báo cáo/slide `T-031`).

**Trạng thái xác minh**

- `uv run ruff check src scripts demo tests` đạt (`All checks passed!`).
- `.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q` đạt `242` test qua `26` file trước đợt đồng bộ tài liệu cuối.
- Đã thử chạy kiểm tra GUI camera `0` trực tiếp (`T-018`), tiến trình thoát sạch (`frames: 7504`, `play_count: 0`) nhưng không thể hoàn tất nghiệm thu tương tác do webcam laptop bị hỏng; `T-018` giữ mở/chờ phần cứng.
- Không có clip test held-out NITYMED nào bị chấm điểm hay xem trước.

## 2026-12-05 - Hợp nhất refactor không đổi hành vi

**Đã rà soát**

- `src/drowsyalert/features/extra.py`, `experiments/replay.py`, `models/ear.py` và các module bản ghi, đánh giá, batch và chú thích liên quan
- Hiến chương Nguyên tắc II và quy tắc bảo trì trong `AGENTS.md`

**Thay đổi ghi nhận**

- Tạo một lớp `CueTracker` dùng chung cho đếm thời gian ngáp và cúi đầu ở cả luồng trích xuất landmark trực tiếp và replay từ frame đã lưu; xóa máy trạng thái trùng lặp riêng trong replay.
- Tách `classify_ear` làm quy tắc EAR hai mắt duy nhất dùng cho `EARBackend` và replay.
- Bổ sung `write_json` và `utils/files.py:file_sha256`; thay thế 5 đoạn ghi JSON và 5 bản sao hàm băm SHA-256.
- Gom gọn mã đọc/ghi CSV chú thích, dùng chung `resolve_device` và xóa file rỗng không tham chiếu `scripts/manual/facial_landmask.py`.
- Đánh dấu hoàn thành `T-172`–`T-177` và cập nhật bảng trạng thái EN/VI lên `177` mã task, `158` hoàn thành, `19` còn mở.

**Trạng thái xác minh**

- `uv run ruff check src scripts demo tests` đạt.
- `uv run python -m pytest -q` đạt `228` test (`226` trước khi thêm 2 test hồi quy mới).
- Replay lại clip validation đã lưu `P1042751_720` cho A/B/C với cấu hình đóng băng của plan: `3.215` frame mỗi phương pháp, `0` sai khác từng trường so với bản ghi lưu sẵn.
- Diff mã nguồn giảm ròng `96` dòng; test tăng `34` dòng; tổng diff theo dõi giảm `7` dòng kể cả hồ sơ task và tài liệu.
- Không có thay đổi hành vi runtime, cờ CLI, giá trị cấu hình hay schema hồ sơ thí nghiệm có chủ ý. Giá trị không hữu hạn sai chuẩn JSON nay bị từ chối tường minh.
- `uv run pytest` vẫn gặp lỗi trampoline của môi trường nên chạy qua `python -m pytest`.
- Không dùng hoặc tuyên bố kết quả trên dữ liệu held-out, webcam, âm thanh hay nghiệm thu phần cứng.

## 2026-11-01 - Replay trên validation và sweep có giới hạn

**Đã rà soát**

- `src/drowsyalert/experiments/batch.py`, `evaluation.py`, `records.py` và `replay.py`
- Kế hoạch batch validation đã lưu, bản ghi chạy, chú thích và bảng so sánh v1.1
- `docs/vi/guides/evaluation-execution.md` và bản tiếng Anh tương ứng

**Thay đổi ghi nhận**

- Bổ sung chế độ replay tất định chỉ chạy trên validation, tính lại trạng thái mắt, đặc trưng thời gian, ngáp, tư thế đầu và quyết định từ quan sát từng frame đã lưu mà không chạy lại Face Landmarker hay đọc lại video.
- Bổ sung lưới cấu hình có giới hạn, metric A/B/C cho từng ứng viên, mã hash cấu hình và bộ chặn validation-only từ chối kế hoạch test và chú thích test.
- Bổ sung `scripts/replay_validation_sweep.py`, `load_batch_plan` và bộ test replay chuyên biệt.
- Đánh dấu `T-157` hoàn thành và cập nhật bảng trạng thái EN/VI lên `171` mã task, `152` hoàn thành, `19` còn mở.

**Trạng thái xác minh**

- Replay bản ghi validation với cấu hình v1.1 đóng băng tái lập chính xác bảng so sánh A/B/C đã lưu: TP `5`, FP `28`, FN `14`, F1 `0.19230769230769232`, độ phủ `0.629932320265611` và độ trễ trung bình `2.904000000000001` giây cho cả A, B và C.
- `python -m pytest tests/test_experiment_replay.py tests/test_experiments.py -q` đạt (`16` test).
- `python -m ruff check src scripts demo tests` đạt.
- `uv run` gặp lỗi đường dẫn trampoline trong môi trường này nên kiểm tra được chạy trực tiếp bằng `.venv`.
- Đây là kết quả chỉ trên validation; chưa có kết quả tập test held-out, cấu hình đóng băng cuối hay tuyên bố cho báo cáo/slide.

## 2026-10-27 - Đối soát trạng thái và tài liệu

**Đã rà soát**

- `.specify/memory/constitution.md`
- `specs/001-drowsyalert/spec.md`, `plan.md`, `tasks.md` và `decisions.md` (cục bộ)
- `docs/vi/research/evaluation-protocol.md` và `docs/vi/research/validation-evaluation-v1.1.md`
- `docs/vi/project/verification.md`, `docs/vi/project/phase6-team-handoff.md`, cả hai thẻ dataset và `README.md`
- Trạng thái nhánh Git và working tree hiện tại

**Thay đổi ghi nhận**

- Đối soát các câu hỏi mở của SPEC và mức sẵn sàng PLAN/TASKS theo Protocol v1.1 của NITYMED và tiến độ Phase 6 hiện tại; không thay đổi hành vi yêu cầu.
- Sửa mô tả sẵn sàng dữ liệu đã cũ trong plan và hai thẻ dataset; tách bạch phần lựa chọn nguồn/protocol đã duyệt với phần chú thích và bằng chứng held-out còn chờ.
- Đối soát trạng thái các quyết định `G0-05` đến `G0-09` với đánh giá CEW đã xong, protocol NITYMED đã duyệt, phần việc ngưỡng còn lại và quyết định hoãn thu hình tình nguyện viên.
- Gỡ phụ thuộc phần cứng webcam/âm thanh của `T-018` ra khỏi `T-022`; đánh dấu `T-022` hoàn thành dựa trên các task con `T-119`–`T-122` và giữ riêng nghiệm thu phần cứng thủ công ở `T-018`.
- Cập nhật tóm tắt G5, Phase 6 và số lượng task: `160` mã task, `147` hoàn thành, `13` còn mở tại thời điểm đó.
- Bổ sung bảng chỉ mục trạng thái task song ngữ EN/VI trong thư mục này.
- Cập nhật README gốc để phản ánh nghiệm thu phần mềm G5, phần việc Phase 6 còn mở và liên kết tới chỉ mục task/nhật ký hoạt động.
- Làm rõ quy tắc ô 1 giây của System Accuracy sau review: độ rộng và bước nhảy 1 giây không chồng lấn; `0.50` là ngưỡng chiếm dụng bên trong từng ô.

**Trạng thái xác minh**

- Đã kiểm tra hai chỉ mục song ngữ khớp cùng `160` mã task và khớp trạng thái checkbox chuẩn tại thời điểm đó.
- `git diff --check` đạt.
- Không chạy kiểm thử ứng dụng trong đợt sửa chỉ tài liệu đó; nghiệm thu webcam/âm thanh thật và đánh giá held-out A/B/C vẫn mở.
- Đã kiểm tra chéo phần làm rõ `1s` qua Protocol §7, tài liệu metric, SPEC `OQ-004` và quyết định `G0-07`; không đổi mã đánh giá hay điểm số.
