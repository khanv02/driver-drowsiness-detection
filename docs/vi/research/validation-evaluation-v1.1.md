# Kết quả đánh giá validation v1.1

Ngày: 2026-10-26 (cập nhật 2026-12-18 với mốc đóng băng T-158 và liên kết held-out Protocol v1.2)
Trạng thái: cấu hình chọn từ validation (`configs/evaluation-v1.1.yaml`, `cfg-2968adb87a17c8fd`) **đã đóng băng ngày 2026-12-18 (`T-158`)** và đã chấm một lần trên tập test held-out tại [heldout-evaluation-v1.2.md](heldout-evaluation-v1.2.md); các số liệu bên dưới chỉ phản ánh tập validation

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
| `configs/evaluation-v1.1.yaml` (tệp đã đóng băng, `T-158`) | `4b945e494cf544f0af31d047603d88519b3bd823726e0193f4b30eff65a845ba` *(ứng viên trước đóng băng `b760e599...`)* |
| Cấu hình chuẩn hóa (`cfg-2968adb87a17c8fd`, chọn ở Giai đoạn 2) | `2968adb87a17c8fd0d911f472ad16f3e70342315f198c7352c058feef961df1f` |
| Cấu hình nền Giai đoạn 1 (`cfg-627e2569290fb5a8`, chuẩn hóa) | `627e2569290fb5a8a2bcc7593131e2b8340e86f28d04b9ccf442d7d1271ee4fc` |
| Danh sách validation (`validation-worklist-v1.1.csv`) | `f0de455c376b09bec6dd5585208ec8cafbbf002f93ce390248cb8738a149891b` |
| Chú thích validation (`validation-annotations-v1.1.csv`) | `c27d4c01b0b37fba8b58bae7893241c94222e7c4c908c06ef241beebb5d74f21` |
| Kế hoạch batch (`batch-plan.json`) | `0404c1dae4dff6773480d24b0b1b27990ec01bfc5efd24f59b25543bd8f07da0` |
| Mã nhận dạng kế hoạch (`plan_sha256`) | `9b95149bb468afd478c29859744649992dcaec5e6f695684a554a3660bb6c82f` |
| Kết quả baseline (`comparison.json`) | `d0d02d8596e03e5d77555a34be2501511d02d10fda672de391eac6f9cd8778e7` |
| Quét replay Giai đoạn 1 (`sweep-v1.1-stage1.json`, tệp) | `6af0e60c9d484464057fc75781698cba2f5a6ffa02124a856bc3e49238556a19` |
| Quét replay Giai đoạn 1 (`sweep_sha256`, chuẩn hóa) | `887d6c17ab547aee50e84f7afb1b90effdd8bef45728dce2b8789d914f5b52ec` |
| Quét replay Giai đoạn 2 (`sweep-v1.1-stage2.json`, tệp) | `cf8dde6cc260c74ec23b07d2ccbb279d076995782fa9d6e7a1c6aaf68a732efe` |
| Quét replay Giai đoạn 2 (`sweep_sha256`, chuẩn hóa) | `045ce808052f65f3723b15087646936fb811ae513d26176340508d55cbc3d4c4` |
| Kiểm chứng pilot (`pilot-v1.1-comparison.json`, tệp) | `38008a7c9bf31d577926d4ba34e6f3e074eb8c44340517cff90ad66b6d945af6` |

*(Các tệp cũ đã bị thay thế: bản quét đơn giai đoạn `sweep-v1.1.json` (`fc518e1041af61abfa091df1aa5557f7cb97a3cd11847b425f777864c0bc3f6b`, ứng viên `cfg-fdfceb765c2df9b0`) và pilot trước đó (`0d8c88c4cef65b1f30effda6b9b74e4cf4168c6d4e35c761c83ab47d8e1cfe4f`) được thay thế bằng quét 2 giai đoạn và pilot mới dưới đây.)*

Các tệp đầu ra bị Git bỏ qua được lưu tại `outputs/results/nitymed-validation-v1.1/`. Lượt chạy baseline dùng commit `c6d89884bfc3828d15a9951112d8735867a3339a`, seed 42, Protocol `drowsyalert-video-eval-v1.1` (`early_tolerance=1.0 s`, `late_tolerance=2.0 s`, `bin_seconds=1.0 s`, `positive_fraction=0.5`, `reference_label=microsleep`) và `configs/evaluation-v1.yaml`.

## Kết quả baseline (`configs/evaluation-v1.yaml`)

Có 19 sự kiện `microsleep` tham chiếu trên `939.72 s` hợp lệ.

| Phương pháp | TP | FP | FN | Precision | Recall | F1 | Độ chính xác hệ thống chính | Độ phủ quan sát | Độ trễ phát hiện TB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: PERCLOS | 5 | 28 | 14 | 0.1515 | 0.2632 | 0.1923 | 0.2860 | 0.6299 | 2.904 s |
| B: PERCLOS + yawn | 5 | 28 | 14 | 0.1515 | 0.2632 | 0.1923 | 0.2701 | 0.6299 | 2.904 s |
| C: PERCLOS + head pose | 5 | 28 | 14 | 0.1515 | 0.2632 | 0.1923 | 0.2860 | 0.6299 | 2.904 s |

Mỗi phương pháp xử lý 23,493 khung hình (5/19 sự kiện khớp, 14 bỏ sót, tỷ lệ báo động giả `170.28` mỗi giờ quan sát hợp lệ). Khoảng khởi động tối thiểu 30 s chiếm `335.24 s` trong `347.76 s` UNKNOWN.

## Quét replay 2 giai đoạn ngoại tuyến trên validation (T-158)

Để giảm tỷ lệ báo động giả từ mức ~160 FA/giờ hợp lệ của ứng viên trước và phân tách Phương pháp B (`ngáp`) cùng Phương pháp C (`tư thế đầu`) khỏi Phương pháp A (`PERCLOS`) chỉ trên các quan sát validation đã lưu, quy trình quét replay được mở rộng thành 2 giai đoạn nối tiếp:

1. **Giai đoạn 1 (`sweep-v1.1-stage1.json`, 150 tổ hợp):** Bắt đầu từ nền đã nới khởi động (`min_valid_seconds: 10.0`, `min_coverage: 0.5`, `cfg-fdfceb765c2df9b0`), quét các ngưỡng PERCLOS và EAR cốt lõi trên `window_seconds` ∈ `{30.0, 60.0}`, `ear_threshold` ∈ `{0.10, 0.12, 0.14, 0.16, 0.18}`, `perclos_threshold` ∈ `{0.20, 0.25, 0.30, 0.35, 0.40}` và `closed_seconds` ∈ `{1.5, 2.0, 2.5}` (`2 * 5 * 5 * 3 = 150` tổ hợp). Toàn bộ `150` ứng viên đạt `aggregate.min_coverage >= 0.85` (tối đa `0.8602`).
2. **Giai đoạn 2 (`sweep-v1.1-stage2.json`, 144 tổ hợp):** Cố định cấu hình nền Giai đoạn 1 (`cfg-627e2569290fb5a8`, giữ `head_pose_reference_degrees: 0.0`), tinh chỉnh tín hiệu ngáp (Phương pháp B) và tư thế đầu (Phương pháp C) trên `combined_perclos_threshold` ∈ `{0.10, 0.15}`, `yawn_threshold` ∈ `{0.35, 0.45, 0.55}`, `yawn_seconds` ∈ `{1.0, 1.5}`, `yawn_count` ∈ `{1, 2}`, `head_down_degrees` ∈ `{10.0, 12.0, 15.0}` và `head_down_seconds` ∈ `{1.0, 1.5}` (`2 * 3 * 2 * 2 * 3 * 2 = 144` tổ hợp). Toàn bộ `144` ứng viên đạt `aggregate.min_coverage >= 0.85` (đều đạt `0.8591`).

Hai quy tắc xếp hạng được áp dụng ở mỗi giai đoạn:
- **Tổng thể (`Bảng 1A` / `Bảng 2A`):** Lọc `aggregate.min_coverage >= 0.85`, tối đa hóa `aggregate.mean_f1`, sau đó ưu tiên `aggregate.max_false_alarms_per_valid_hour` thấp nhất và `aggregate.mean_detected_latency_seconds` thấp nhất.
- **FA thấp (`Bảng 1B` / `Bảng 2B`):** Lọc `aggregate.min_coverage >= 0.85`, `aggregate.max_false_alarms_per_valid_hour <= 60.0` và `aggregate.total_tp > 0`; xếp hạng theo `aggregate.mean_f1` cao nhất, tiếp theo là trung bình `primary_system_accuracy` của A/B/C cao nhất, rồi `aggregate.max_false_alarms_per_valid_hour` thấp nhất.

### Giai đoạn 1: Bảng 1A — Top-5 tổng thể (`min_coverage >= 0.85`)

| Hạng | Mã ứng viên | Tham số (`win / ear / perclos / closed`) | Min cov | Mean F1 | Max FA / giờ hợp lệ | Độ trễ TB | Tổng TP / FP / FN (A+B+C) | TB sys acc | Config SHA-256 |
|---:|---|---|---:|---:|---:|---:|---|---:|---|
| 1 | `cfg-3309792422d0b835` | `60 / 0.18 / 0.40 / 1.5` | 0.8602 | 0.5640 | 80.17 | 1.149 s | `42 / 50 / 15` | 0.7772 | `3309792422d0b835532043d99f1a1c597070d8823d4a6d0ba8dc68305da8e82a` |
| 2 | `cfg-627e2569290fb5a8` | `60 / 0.18 / 0.40 / 2.0` | 0.8591 | 0.5413 | 53.51 | 1.444 s | `33 / 32 / 24` | 0.7740 | `627e2569290fb5a8a2bcc7593131e2b8340e86f28d04b9ccf442d7d1271ee4fc` |
| 3 | `cfg-fd7232ee45ee934a` | `60 / 0.18 / 0.40 / 2.5` | 0.8586 | 0.5313 | 44.62 | 1.664 s | `30 / 26 / 27` | 0.7730 | `fd7232ee45ee934a59e2ce97724786999398adecc8138e828e7d7db9b67e52b2` |
| 4 | `cfg-7a1336871161a4e1` | `60 / 0.16 / 0.40 / 1.5` | 0.8595 | 0.5040 | 66.85 | 1.185 s | `33 / 41 / 24` | 0.7846 | `7a1336871161a4e117927578eedb394c5fea3486ed0d56b1f54eb82c241cb213` |
| 5 | `cfg-453d2e6d0c0f946d` | `60 / 0.16 / 0.40 / 2.0` | 0.8590 | 0.4782 | 49.06 | 1.538 s | `27 / 29 / 30` | 0.7825 | `453d2e6d0c0f946d057f6602b5a9655a34bd8eb7fd36f0b7ae3ddb3a0429033a` |

### Giai đoạn 1: Bảng 1B — Top-5 FA thấp (`<= 60 FA/giờ`, `TP > 0`; `69/150` đạt ngưỡng)

| Hạng | Mã ứng viên | Tham số (`win / ear / perclos / closed`) | Min cov | Mean F1 | Max FA / giờ hợp lệ | Độ trễ TB | Tổng TP / FP / FN (A+B+C) | TB sys acc | Config SHA-256 |
|---:|---|---|---:|---:|---:|---:|---|---:|---|
| 1 | `cfg-627e2569290fb5a8` | `60 / 0.18 / 0.40 / 2.0` | 0.8591 | 0.5413 | 53.51 | 1.444 s | `33 / 32 / 24` | 0.7740 | `627e2569290fb5a8a2bcc7593131e2b8340e86f28d04b9ccf442d7d1271ee4fc` |
| 2 | `cfg-fd7232ee45ee934a` | `60 / 0.18 / 0.40 / 2.5` | 0.8586 | 0.5313 | 44.62 | 1.664 s | `30 / 26 / 27` | 0.7730 | `fd7232ee45ee934a59e2ce97724786999398adecc8138e828e7d7db9b67e52b2` |
| 3 | `cfg-453d2e6d0c0f946d` | `60 / 0.16 / 0.40 / 2.0` | 0.8590 | 0.4782 | 49.06 | 1.538 s | `27 / 29 / 30` | 0.7825 | `453d2e6d0c0f946d057f6602b5a9655a34bd8eb7fd36f0b7ae3ddb3a0429033a` |
| 4 | `cfg-b0fda1fe5f1d5df4` | `30 / 0.14 / 0.40 / 1.5` | 0.8595 | 0.4658 | 53.48 | 1.142 s | `27 / 32 / 30` | 0.7956 | `b0fda1fe5f1d5df4ec4f16962c602dbd61294899dfb22414986afae889cc1c05` |
| 5 | `cfg-5106b27bb94b18cb` | `60 / 0.16 / 0.40 / 2.5` | 0.8585 | 0.4619 | 40.16 | 1.825 s | `24 / 23 / 33` | 0.7814 | `5106b27bb94b18cbb37909e763b3ab442737b7dd72ffab76f4b8e6d1ca58f776` |

Hạng #1 của Bảng 1B (`cfg-627e2569290fb5a8`, chỉ mục quét 149) được chọn làm cấu hình nền cho Giai đoạn 2: so với hạng #1 của Bảng 1A (`cfg-3309792422d0b835`), cấu hình này giảm `max_false_alarms_per_valid_hour` từ `80.17` xuống `53.51` và chỉ đổi lại `-0.0227` mean F1 (`0.5640` -> `0.5413`). Lưu ý `perclos_threshold: 0.40` nằm ở biên trên của lưới Giai đoạn 1.

### Giai đoạn 2: Bảng 2A — Top-5 tổng thể (`min_coverage >= 0.85`)

Cả 10 dòng trong Bảng 2A và Bảng 2B đều có cùng chỉ số sự kiện tổng hợp: `min_coverage = 0.8591`, `mean_f1 = 0.5482`, `max_false_alarms_per_valid_hour = 53.51`, `mean_detected_latency_seconds = 1.570 s` và `Tổng TP / FP / FN (A+B+C) = 34 / 33 / 23`.

| Hạng | Mã ứng viên | Tham số (`comb / yThr / yS / yCnt / hdDeg / hdS`) | Min cov | Mean F1 | Max FA / giờ hợp lệ | Độ trễ TB | Tổng TP / FP / FN | TB sys acc | Config SHA-256 |
|---:|---|---|---:|---:|---:|---:|---|---:|---|
| 1 | `cfg-b12f4b3ce6ffea9f` | `0.15 / 0.35 / 1.0 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7790 | `b12f4b3ce6ffea9f4c017f43dd81fa62a3dc22c3564372818970e1e8e3bb195a` |
| 2 | `cfg-dc428948b883c07f` | `0.15 / 0.35 / 1.5 / 1 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7758 | `dc428948b883c07f67a6c4f9a0fc53c8330f07b9871d24950fc6afc140d9820d` |
| 3 | `cfg-2968adb87a17c8fd` | `0.15 / 0.35 / 1.5 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7793 | `2968adb87a17c8fd0d911f472ad16f3e70342315f198c7352c058feef961df1f` |
| 4 | `cfg-8674f44b2a4f8e7e` | `0.15 / 0.45 / 1.0 / 1 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7758 | `8674f44b2a4f8e7ea3d698078aa095de9b1244b1c17e1043ac33a1ceb186bf48` |
| 5 | `cfg-894a25b5db9a0b77` | `0.15 / 0.45 / 1.0 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7790 | `894a25b5db9a0b77670533832a7aca20088dc553a6d6a849edd2bcdd7180e59c` |

### Giai đoạn 2: Bảng 2B — Top-5 FA thấp (`<= 60 FA/giờ`, `TP > 0`; `66/144` đạt ngưỡng)

| Hạng | Mã ứng viên | Tham số (`comb / yThr / yS / yCnt / hdDeg / hdS`) | Min cov | Mean F1 | Max FA / giờ hợp lệ | Độ trễ TB | Tổng TP / FP / FN | TB sys acc | Config SHA-256 |
|---:|---|---|---:|---:|---:|---:|---|---:|---|
| 1 | `cfg-2968adb87a17c8fd` | `0.15 / 0.35 / 1.5 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7793 | `2968adb87a17c8fd0d911f472ad16f3e70342315f198c7352c058feef961df1f` |
| 2 | `cfg-671fd33af8029f19` | `0.15 / 0.45 / 1.5 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7793 | `671fd33af8029f19af81c8a446c4ff154bfcf50e93fe6f0814efc426eb2e0011` |
| 3 | `cfg-30fc298efa760f45` | `0.15 / 0.55 / 1.5 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7793 | `30fc298efa760f45b0082c1a3f51278366bd5afdb2c334a2e0a47638e2f3170b` |
| 4 | `cfg-b12f4b3ce6ffea9f` | `0.15 / 0.35 / 1.0 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7790 | `b12f4b3ce6ffea9f4c017f43dd81fa62a3dc22c3564372818970e1e8e3bb195a` |
| 5 | `cfg-894a25b5db9a0b77` | `0.15 / 0.45 / 1.0 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7790 | `894a25b5db9a0b77670533832a7aca20088dc553a6d6a849edd2bcdd7180e59c` |

**Phân tách A/B/C và lựa chọn Giai đoạn 2:** Phương pháp A giữ cố định qua toàn bộ 144 tổ hợp Giai đoạn 2 ở mức `TP=11, FP=10, FN=8` (`F1=0.5500`). Phương pháp B và C đã tách nhẹ khỏi A: Phương pháp B cho 4 kết quả khác nhau và không vượt A (tốt nhất `TP=11, FP=11, FN=8`, `F1=0.5366`), còn Phương pháp C cho 9 kết quả khác nhau và tăng `+1 TP` (tốt nhất `TP=12, FP=12, FN=7`, `F1=0.5581`). Ứng viên `cfg-2968adb87a17c8fd` (hạng #1 Bảng 2B, chỉ mục quét 93; đồng hạng đầu Bảng 2A về F1/FA/độ trễ và có trung bình `primary_system_accuracy` cao nhất `0.7793`) được ghi vào `configs/evaluation-v1.1.yaml` (SHA-256 ứng viên trước đóng băng `b760e599c9ca414a0d38316164f6b4a3892a1e81fbca8b9a3d753da862c1fb04`) và sau đó được chủ dự án đóng băng ngày 2026-12-18 (SHA-256 tệp đóng băng `4b945e494cf544f0af31d047603d88519b3bd823726e0193f4b30eff65a845ba`, SHA-256 chuẩn hóa không đổi `2968adb87a17c8fd0d911f472ad16f3e70342315f198c7352c058feef961df1f`).

Tham số cập nhật trong `configs/evaluation-v1.1.yaml` (giữ `head_pose_reference_degrees: 0.0` và toàn bộ các trường không quét từ `configs/evaluation-v1.yaml`):
- PERCLOS / EAR cốt lõi: `window_seconds: 60.0`, `min_valid_seconds: 10.0`, `min_coverage: 0.5`, `ear_threshold: 0.18`, `closed_seconds: 2.0`, `perclos_threshold: 0.40`
- Tín hiệu phụ (Phương pháp B & C): `combined_perclos_threshold: 0.15`, `yawn_threshold: 0.35`, `yawn_seconds: 1.5`, `yawn_count: 2`, `head_pose_reference_degrees: 0.0`, `head_down_degrees: 12.0`, `head_down_seconds: 1.0`

## Kiểm chứng pilot tất định trên validation (T-148)

Chạy lại 12 clip validation trực tiếp từ `configs/evaluation-v1.1.yaml` bằng `replay_run_record` + `evaluate_method_runs` cho kết quả khớp tuyệt đối với ứng viên `cfg-2968adb87a17c8fd` trên cả 3 phương pháp (`outputs/results/nitymed-validation-v1.1/pilot-v1.1-comparison.json`, SHA-256 `38008a7c9bf31d577926d4ba34e6f3e074eb8c44340517cff90ad66b6d945af6`, 19 sự kiện tham chiếu, `23,493` khung hình/phương pháp, `807.32 s` hợp lệ, `132.40 s` UNKNOWN):

| Phương pháp | TP | FP | FN | Precision | Recall | F1 | FA / giờ hợp lệ | Độ chính xác hệ thống chính | Độ chính xác phần quan sát | Độ phủ quan sát | Độ trễ phát hiện TB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: PERCLOS | 11 | 10 | 8 | 0.5238 | 0.5789 | 0.5500 | 44.59 | 0.7828 | 0.9067 | 0.8591 | 1.444 s |
| B: PERCLOS + yawn | 11 | 11 | 8 | 0.5000 | 0.5789 | 0.5366 | 49.05 | 0.7722 | 0.8945 | 0.8591 | 1.444 s |
| C: PERCLOS + head pose | 12 | 12 | 7 | 0.5000 | 0.6316 | 0.5581 | 53.51 | 0.7828 | 0.9067 | 0.8591 | 1.823 s |

So với baseline (`configs/evaluation-v1.yaml`), thời lượng UNKNOWN do khởi động cửa sổ giảm từ `335.24 s` (`8,381` khoảng) xuống `119.88 s` (`2,997` khoảng), tăng thời lượng hợp lệ từ `591.96 s` lên `807.32 s` (coverage `0.6299` -> `0.8591`), cải thiện độ chính xác hệ thống chính (`0.2860` -> `0.7828` cho A/C; `0.2701` -> `0.7722` cho B), giảm mạnh tỷ lệ báo động giả (`170.28` -> `44.59`–`53.51` FA/giờ hợp lệ), tăng F1 sự kiện (`0.1923` -> `0.5366`–`0.5581`) và giảm độ trễ phát hiện trung bình (`2.904 s` -> `1.444 s` cho A/B, `1.823 s` cho C trên 12 sự kiện phát hiện được).

## Cách diễn giải, giới hạn và bước tiếp theo

- **Chỉ là kết quả validation**: Toàn bộ số liệu trên chỉ áp dụng cho 12 clip validation do con người rà soát và **không** phải kết quả held-out. 26 clip test held-out được giữ nguyên hoàn toàn trong suốt quá trình tinh chỉnh trên validation; lần chạy đánh giá một chiều bằng chú thích AI mù (`T-149`) được công bố tách riêng tại [heldout-evaluation-v1.2.md](heldout-evaluation-v1.2.md).
- **Đã hoàn tất đóng băng cấu hình**: `configs/evaluation-v1.1.yaml` (`cfg-2968adb87a17c8fd`) đã được chủ dự án đóng băng ngày 2026-12-18 (`T-158`), giữ nguyên toàn bộ tham số trước khi chạy trên tập test held-out.
- **Thiên lệch tinh chỉnh & chênh lệch A/B/C nhỏ**: Toàn bộ ứng viên trong cả 2 giai đoạn được tối ưu và chọn trên cùng 12 clip validation (và `perclos_threshold: 0.40` nằm ở biên trên của lưới Giai đoạn 1), nên số liệu validation mang tính lạc quan. Chênh lệch giữa A/B/C chỉ ở mức `1`–`2` sự kiện (`11`–`12` TP, `10`–`12` FP) và không có ý nghĩa thống kê.
- **Nguyên tắc diễn giải và giới hạn**: Không gán `UNKNOWN` thành `NORMAL`. Độ trễ chỉ tính trên các sự kiện được phát hiện (`11` cho A/B, `12` cho C; `7`–`8` sự kiện bị bỏ sót), chú thích do một người thực hiện với quy ước chuẩn hóa thời lượng đã công bố, và mã người tham gia cùng thẻ điều kiện vẫn là `unknown`/chưa khả dụng. Kết quả CEW chỉ đo phân loại ảnh mắt, không phản ánh hiệu suất phát hiện buồn ngủ trên video.
