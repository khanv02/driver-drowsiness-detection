# Kết quả đánh giá validation v1.1

Ngày: 2026-10-26 (cập nhật quét cấu hình validation và pilot Giai đoạn 6)  
Trạng thái: đã chọn cấu hình ứng viên trên tập validation (`configs/evaluation-v1.1.yaml`, chờ người dùng rà soát và đóng băng cho T-158); **không** phải kết luận trên tập test held-out

## Phạm vi, kiểm toán manifest (T-139) và mã băm nhận dạng

Kết quả kiểm toán tại `data/processed/nitymed/` xác nhận tách biệt hoàn toàn giữa 12 clip validation đã rà soát và 26 clip test held-out:

- `video-manifest.csv` (126 clip, SHA-256 `a041337820fdf8956888667ecbc194fe3907081148062bd8ae9763c6b7883747`): chứa đủ 38 clip của split với 0 sai lệch SHA-256.
- `evaluation-split-v1.1.csv` (38 dòng, SHA-256 `13f0133e0b729a1b45fb480dab32cccea64aabe37154f130005e5ed15ddcf65e`): gồm 12 clip `validation` và 26 clip `test`, không giao nhau (0 trùng lặp).
- `validation-worklist-v1.1.csv` (12 dòng, SHA-256 `f0de455c376b09bec6dd5585208ec8cafbbf002f93ce390248cb8738a149891b`): khớp chính xác 12 clip `validation`; cả 12 clip đều ở trạng thái `review_status = reviewed`, tổng thời lượng `939.72 s` (`23,493` khung hình cho mỗi phương pháp).
- `evaluation-worklist-v1.1.csv` (38 dòng, SHA-256 `3dbf0b80eadb6bdfc3c3eb51ede0ac7b63a72942948b53699bb8618975e04378`): 12 dòng `validation` có trạng thái `reviewed` và 26 dòng `test` vẫn ở trạng thái `pending` (chưa đụng tới cho T-159).
- `validation-annotations-v1.1.csv` (37 dòng, SHA-256 `c27d4c01b0b37fba8b58bae7893241c94222e7c4c908c06ef241beebb5d74f21`): `19` sự kiện `microsleep` và `18` sự kiện `yawn` trên 11 clip validation (`P1043106_720` đã rà soát với 0 sự kiện); toàn bộ dòng có `split = validation`, 0 trùng lặp với tập test.

| Thành phần | SHA-256 |
|---|---|
| `configs/evaluation-v1.yaml` (baseline) | `4e8d7a5b586f9a90d730d06371b14ec937e61d06ee5e835e755dc90be402f5d3` |
| `configs/evaluation-v1.1.yaml` (tệp cấu hình ứng viên) | `a8e05ef6f754927d5d7f1d837528bdd52f7158b2681fe48d8de2355b58853e44` |
| Cấu hình chuẩn hóa (`cfg-fdfceb765c2df9b0`) | `fdfceb765c2df9b05e18ef52d91260998dad9cc3f07de628a27c468c1f11c901` |
| Danh sách validation (`validation-worklist-v1.1.csv`) | `f0de455c376b09bec6dd5585208ec8cafbbf002f93ce390248cb8738a149891b` |
| Chú thích validation (`validation-annotations-v1.1.csv`) | `c27d4c01b0b37fba8b58bae7893241c94222e7c4c908c06ef241beebb5d74f21` |
| Kế hoạch batch (`batch-plan.json`) | `0404c1dae4dff6773480d24b0b1b27990ec01bfc5efd24f59b25543bd8f07da0` |
| Mã nhận dạng kế hoạch (`plan_sha256`) | `9b95149bb468afd478c29859744649992dcaec5e6f695684a554a3660bb6c82f` |
| Kết quả baseline (`comparison.json`) | `d0d02d8596e03e5d77555a34be2501511d02d10fda672de391eac6f9cd8778e7` |
| Kết quả quét replay (`sweep-v1.1.json`, tệp) | `fc518e1041af61abfa091df1aa5557f7cb97a3cd11847b425f777864c0bc3f6b` |
| Kết quả quét replay (`sweep_sha256`, chuẩn hóa) | `ea0f4d8e1cd2e25bcd42a6a2f0dc3f3b92b4c17d7b0ee1287b3bcac40284892c` |
| Kiểm chứng pilot (`pilot-v1.1-comparison.json`, tệp) | `0d8c88c4cef65b1f30effda6b9b74e4cf4168c6d4e35c761c83ab47d8e1cfe4f` |

Các tệp đầu ra bị Git bỏ qua được lưu tại `outputs/results/nitymed-validation-v1.1/`. Lượt chạy baseline dùng commit `c6d89884bfc3828d15a9951112d8735867a3339a`, seed 42, Protocol `drowsyalert-video-eval-v1.1` (`early_tolerance=1.0 s`, `late_tolerance=2.0 s`, `bin_seconds=1.0 s`, `positive_fraction=0.5`, `reference_label=microsleep`) và `configs/evaluation-v1.yaml`.

## Kết quả baseline (`configs/evaluation-v1.yaml`)

Có 19 sự kiện `microsleep` tham chiếu trên `939.72 s` hợp lệ.

| Phương pháp | TP | FP | FN | Precision | Recall | F1 | Độ chính xác hệ thống chính | Độ phủ quan sát | Độ trễ phát hiện TB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: PERCLOS | 5 | 28 | 14 | 0.1515 | 0.2632 | 0.1923 | 0.2860 | 0.6299 | 2.904 s |
| B: PERCLOS + yawn | 5 | 28 | 14 | 0.1515 | 0.2632 | 0.1923 | 0.2701 | 0.6299 | 2.904 s |
| C: PERCLOS + head pose | 5 | 28 | 14 | 0.1515 | 0.2632 | 0.1923 | 0.2860 | 0.6299 | 2.904 s |

Mỗi phương pháp xử lý 23,493 khung hình (5/19 sự kiện khớp, 14 bỏ sót, tỷ lệ báo động giả `170.28` mỗi giờ quan sát hợp lệ). Khoảng khởi động tối thiểu 30 s chiếm `335.24 s` trong `347.76 s` UNKNOWN.

## Quét replay ngoại tuyến trên validation (T-158)

`sweep-v1.1.json` đánh giá toàn bộ 288 cấu hình hợp lệ trong không gian tìm kiếm có giới hạn (`window_seconds` ∈ `{20, 30, 60}`, `min_valid_seconds` ∈ `{10, 20, 30}` với `min_valid_seconds <= window_seconds`, `min_coverage` ∈ `{0.5, 0.8}`, `perclos_threshold` ∈ `{0.10, 0.15, 0.20}`, `closed_seconds` ∈ `{1.5, 2.0}`, `ear_threshold` ∈ `{0.18, 0.21, 0.24}`) chỉ trên các quan sát validation đã lưu.

Bộ lọc và quy tắc xếp hạng:
1. Lọc `aggregate.min_coverage >= 0.85` (108/288 ứng viên đạt ngưỡng; mức cao nhất đạt `0.8612`, không cần hạ ngưỡng).
2. Tối đa hóa `aggregate.mean_f1`.
3. Nếu hòa, ưu tiên `aggregate.max_false_alarms_per_valid_hour` thấp nhất, sau đó `aggregate.mean_detected_latency_seconds` thấp nhất.

### Top-5 ứng viên trên validation (`min_coverage >= 0.85`)

| Hạng | Mã ứng viên | Tham số (`win / min_val / min_cov / perclos / closed / ear`) | Min coverage | Mean F1 | Max FA / giờ hợp lệ | Độ trễ TB | Tổng TP / FP / FN (A+B+C) | Config SHA-256 |
|---:|---|---|---:|---:|---:|---:|---|---|
| 1 | `cfg-fdfceb765c2df9b0` | `60 / 10 / 0.5 / 0.20 / 1.5 / 0.18` | 0.8602 | 0.1658 | 164.79 | 1.608 s | `15 / 109 / 42` | `fdfceb765c2df9b05e18ef52d91260998dad9cc3f07de628a27c468c1f11c901` |
| 2 | `cfg-60a31486b06726a8` | `60 / 10 / 0.8 / 0.20 / 1.5 / 0.18` | 0.8528 | 0.1658 | 166.22 | 1.608 s | `15 / 109 / 42` | `60a31486b06726a85a3b109c016233042a8230a6925d3cbe645e7c2dbaa40b2f` |
| 3 | `cfg-00aa875ce65602ab` | `30 / 10 / 0.8 / 0.10 / 1.5 / 0.21` | 0.8537 | 0.1644 | 215.41 | 1.593 s | `18 / 144 / 39` | `00aa875ce65602ab60095bbc50114a8b12a4f1658c83b7a6a268d86fc1480a66` |
| 4 | `cfg-84416f5bf569371f` | `60 / 10 / 0.5 / 0.15 / 1.5 / 0.18` | 0.8602 | 0.1631 | 169.24 | 1.800 s | `15 / 112 / 42` | `84416f5bf569371f8740ac4e67059ef39348a9f809a02b36597f6f785a0b34aa` |
| 5 | `cfg-9a38ad3243a3e0c7` | `60 / 10 / 0.8 / 0.15 / 1.5 / 0.18` | 0.8528 | 0.1631 | 170.71 | 1.800 s | `15 / 112 / 42` | `9a38ad3243a3e0c7dbffd1bdca60924474dfb980195fc5b100598c53a2c88fc2` |

Ứng viên được chọn tại `configs/evaluation-v1.1.yaml` (`cfg-fdfceb765c2df9b0`, chỉ mục quét 193) cập nhật `ear_threshold: 0.18`, `closed_seconds: 1.5`, `min_valid_seconds: 10.0`, `min_coverage: 0.5`, đồng thời giữ nguyên `window_seconds: 60.0`, `perclos_threshold: 0.20` và toàn bộ các trường không quét từ `configs/evaluation-v1.yaml`.

## Kiểm chứng pilot tất định trên validation (T-148)

Chạy lại 12 clip validation trực tiếp từ `configs/evaluation-v1.1.yaml` bằng `replay_run_record` + `evaluate_method_runs` cho kết quả khớp tuyệt đối với ứng viên `cfg-fdfceb765c2df9b0` trên cả 3 phương pháp (`outputs/results/nitymed-validation-v1.1/pilot-v1.1-comparison.json`, SHA-256 `0d8c88c4cef65b1f30effda6b9b74e4cf4168c6d4e35c761c83ab47d8e1cfe4f`):

| Phương pháp | TP | FP | FN | Precision | Recall | F1 | FA / giờ hợp lệ | Độ chính xác hệ thống chính | Độ chính xác phần quan sát | Độ phủ quan sát | Độ trễ phát hiện TB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: PERCLOS | 5 | 36 | 14 | 0.1220 | 0.2632 | 0.1667 | 160.33 | 0.4714 | 0.5460 | 0.8602 | 1.608 s |
| B: PERCLOS + yawn | 5 | 37 | 14 | 0.1190 | 0.2632 | 0.1639 | 164.79 | 0.4555 | 0.5276 | 0.8602 | 1.608 s |
| C: PERCLOS + head pose | 5 | 36 | 14 | 0.1220 | 0.2632 | 0.1667 | 160.33 | 0.4714 | 0.5460 | 0.8602 | 1.608 s |

So với baseline, thời lượng UNKNOWN do khởi động cửa sổ giảm từ `335.24 s` (`8,381` khoảng) xuống `118.88 s` (`2,972` khoảng), tăng thời lượng hợp lệ từ `591.96 s` lên `808.32 s` (coverage `0.6299` -> `0.8602`), cải thiện độ chính xác hệ thống chính (`0.2860` -> `0.4714` cho A/C) và giảm độ trễ phát hiện trung bình (`2.904 s` -> `1.608 s`). Phần thời lượng mới quan sát thêm (`216.36 s`) cùng ngưỡng `ear_threshold: 0.18` làm phát sinh thêm `8` báo động giả (`28` -> `36` ở A/C, `37` ở B), khiến F1 sự kiện giảm nhẹ (`0.1923` -> `0.1667`/`0.1639`) nhưng tỷ lệ FA/giờ hợp lệ giảm (`170.28` -> `160.33`/`164.79`).

## Cách diễn giải, giới hạn và bước tiếp theo

- **Chỉ là kết quả validation**: Toàn bộ số liệu trên chỉ áp dụng cho 12 clip validation đã rà soát. 26 clip test held-out vẫn đang ở trạng thái `pending` chờ rà soát/chú thích thủ công (T-159) và chưa từng được mở xem, chạy hay chấm điểm.
- **Chờ đóng băng chính thức**: `configs/evaluation-v1.1.yaml` là cấu hình ứng viên từ validation, cần người dùng rà soát và đóng băng cho T-158 trước khi chạy T-159 / T-149.
- **Nguyên tắc diễn giải và giới hạn**: Không gán `UNKNOWN` thành `NORMAL`. Tỷ lệ báo động giả vẫn cao (`160.33--164.79` lần/giờ hợp lệ), phương pháp C trùng kết quả với A ở `head_pose_reference_degrees: 0.0`, chú thích do một người thực hiện với quy ước chuẩn hóa thời lượng đã công bố, và mã người tham gia cùng thẻ điều kiện vẫn chưa khả dụng. Độ trễ chỉ tính trên 5 sự kiện được phát hiện (14 sự kiện bị bỏ sót). Kết quả CEW chỉ đo phân loại ảnh mắt, không phản ánh hiệu suất phát hiện buồn ngủ trên video.
