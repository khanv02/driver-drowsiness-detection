# Kết quả đánh giá held-out NITYMED v1.2

Ngày: 2026-12-18
Protocol: `drowsyalert-video-eval-v1.2`
Trạng thái: **Đã hoàn tất đánh giá một chiều chính thức trên tập test held-out cho A/B/C (`T-149` / `T-027`)** với cấu hình đóng băng `configs/evaluation-v1.1.yaml` (`T-158`) và chú thích trực quan AI mù (`T-159`, `T-139`)

## Phạm vi, đóng băng cấu hình và xuất xứ artifact

Ngày 2026-12-18, chủ dự án đã đóng băng `configs/evaluation-v1.1.yaml` (chỉ cập nhật chú thích đầu tệp, giữ nguyên toàn bộ tham số của `cfg-2968adb87a17c8fd`) và phê duyệt Sửa đổi Protocol v1.2 (`ai_visual_blind_review`) để chú thích và chấm điểm đúng một lần 26 clip `test` held-out của NITYMED (`seed=42`, `code_revision=bef20eb38c8940ac2b26886f1eb56c18d3f7562c`, `early_tolerance=1.0 s`, `late_tolerance=2.0 s`, `bin_seconds=1.0 s`, `positive_fraction=0.5`, `reference_label=microsleep`).

- **Tách biệt phân vùng**: `evaluation-split-v1.1.csv` (`2e4e0ea7eb2e529ea2db2f692444768a4de91023d9ce29829bcbdab911cbd047`) tách `12` clip `validation` (`6` microsleep + `6` yawning) khỏi `26` clip `test` (`13` microsleep + `13` yawning) với `0` trùng lặp clip hay mã hash.
- **Chú thích tập test (`v1.2`)**: `test-annotations-v1.2-ai-blind.csv` gồm `159` khoảng sự kiện trên `25/26` clip test (`P1043114_720` được rà soát với `0` sự kiện): `108` `microsleep` và `51` `yawn`. Toàn bộ dòng mang `split=test`, `annotation_source="ai_visual_blind_review"`, `annotator_id="ai-visual-blind-reviewer"`, `adjudication="not_applicable"`, `confidence="not_provided"`, `0` clip validation, và đạt kiểm tra `validate_annotations(..., require_final=True)`. 12 clip validation vẫn giữ `independent_human_review` (`single_reviewer`) tại `validation-annotations-v1.1.csv`.
- **Thực thi**: `78 / 78` lượt chạy batch (`26` clip x `3` phương pháp, `50,291` khung hình/phương pháp) hoàn thành với `0` lỗi hay bỏ qua, dùng nguồn mắt `landmark_ear` và `head_pose_reference_degrees: 0.0`.

| Thành phần | SHA-256 / Định danh |
|---|---|
| `configs/evaluation-v1.1.yaml` (tệp đã đóng băng) | `4b945e494cf544f0af31d047603d88519b3bd823726e0193f4b30eff65a845ba` |
| Cấu hình chuẩn hóa (`cfg-2968adb87a17c8fd`) | `2968adb87a17c8fd0d911f472ad16f3e70342315f198c7352c058feef961df1f` |
| Split chuẩn hóa (`evaluation-split-v1.1.csv`) | `2e4e0ea7eb2e529ea2db2f692444768a4de91023d9ce29829bcbdab911cbd047` |
| `data/processed/nitymed/test-worklist-v1.2-ai-blind.csv` | `48d3a2dd219d60fb0a51bb2d935d72db49cfdd486edeabd8abc7b3b1afdbb0cd` |
| `data/processed/nitymed/test-annotations-draft-v1.2-ai-blind.csv` | `d9ff76915563801b2f252fe405eee507a9eb268f169289b351dfe467002ba6ed` |
| `data/processed/nitymed/test-annotations-v1.2-ai-blind.csv` (tệp) | `fa6860b70d639f00aae34baeae64a54a44e29d8c92b428dea7d62e7efd43b77f` |
| `annotation_manifest_sha256` (chuẩn hóa) | `ccfced3fd6682af0f70861bc1870603a9ca497a148cfc9ff5a3a4694122b08f7` |
| `outputs/results/nitymed-test-v1.2/batch-plan.json` (tệp) | `7bc5f5e5fc4343d92b10adadc2bd66d842a8aa48b6cf6ba8d493a8f5b4f5d283` |
| Mã nhận dạng kế hoạch (`plan_sha256`) | `3922107c0e375a916304371bc8a61fc0849350b8c24f4fc367fda30a00433d91` |
| `outputs/results/nitymed-test-v1.2/comparison.json` (tệp) | `93d47c451d2d300c5471a128c3ca6d83b0cdbf614e79b882e3790a6a7038f5a5` |

## Kết quả A/B/C chính thức trên tập test held-out (`108` sự kiện `microsleep` tham chiếu)

Tổng thời lượng media đủ điều kiện là `2,011.64 s` (`0.5588 giờ`), thời lượng quan sát hợp lệ là `1,714.84 s` (`0.4763 giờ`) và thời lượng `UNKNOWN` là `296.80 s` (độ phủ khoảng `0.8525`). Trên lưới System Accuracy 1 giây (`2,021` ô), có `1,740` ô quan sát được và `281` ô `UNKNOWN` (độ phủ ô `0.8610`).

| Phương pháp | Số cảnh báo | TP | FP | FN | Precision | Recall | F1 | FA / giờ hợp lệ | Độ trễ TB | Độ trễ trung vị | Độ chính xác hệ thống chính | Độ chính xác phần quan sát | Độ phủ quan sát | Xử lý TB (ms/frame) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: PERCLOS | 11 | 7 | 4 | 101 | 0.6364 | 0.0648 | 0.1176 | 8.40 | 1.624 s | 1.800 s | 0.7476 | 0.8684 | 0.8525 | 25.20 ms |
| B: PERCLOS + yawn | 14 | 7 | 7 | 101 | 0.5000 | 0.0648 | 0.1148 | 14.70 | 1.624 s | 1.800 s | 0.7209 | 0.8374 | 0.8525 | 11.93 ms |
| C: PERCLOS + head pose | 22 | 14 | 8 | 94 | 0.6364 | 0.1296 | 0.2154 | 16.79 | 1.524 s | 1.480 s | 0.7472 | 0.8678 | 0.8525 | 11.86 ms |

Chi tiết đếm ô hệ thống (`2,021` tổng ô, `281` ô `UNKNOWN`, `219` ô `FN`, `4` ô `TP` ở cả 3 phương pháp):
- **Phương pháp A**: `1,511 / 2,021` ô đúng (`tp=4, fp=10, tn=1507, fn=219`), primary accuracy `0.7476`, observed-only accuracy `0.8684`.
- **Phương pháp B**: `1,457 / 2,021` ô đúng (`tp=4, fp=64, tn=1453, fn=219`), primary accuracy `0.7209`, observed-only accuracy `0.8374`.
- **Phương pháp C**: `1,510 / 2,021` ô đúng (`tp=4, fp=11, tn=1506, fn=219`), primary accuracy `0.7472`, observed-only accuracy `0.8678`.

## Phân tích mất quan sát, độ trễ và thông lượng xử lý

- **Phân rã thời lượng `UNKNOWN` dùng chung (`296.80 s` qua `7,420` khoảng, giống nhau ở A/B/C):**
  - `Window warming up: insufficient valid coverage`: `260.64 s` (`6,516` khoảng)
  - `No face`: `33.24 s` (`831` khoảng)
  - `Multiple faces`: `2.76 s` (`69` khoảng)
  - `right eye too small`: `0.16 s` (`4` khoảng)
- **Phân phối độ trễ (chỉ tính trên các sự kiện được phát hiện):**
  - **Phương pháp A & B (`7` phát hiện, `101` bỏ sót):** trung bình `1.624 s`, trung vị `1.800 s`, min `0.160 s`, max `3.960 s`.
  - **Phương pháp C (`14` phát hiện, `94` bỏ sót):** trung bình `1.524 s`, trung vị `1.480 s`, min `0.160 s`, max `3.960 s`.
- **Thông lượng xử lý thực thi (trên CPU máy thử nghiệm, tách biệt với độ trễ cảnh báo theo media time):**
  - **Phương pháp A:** trung bình `25.20 ms/frame` (trung vị `28.87 ms`, wall `1,453.03 s`).
  - **Phương pháp B:** trung bình `11.93 ms/frame` (trung vị `11.55 ms`, wall `734.85 s`).
  - **Phương pháp C:** trung bình `11.86 ms/frame` (trung vị `11.53 ms`, wall `725.41 s`).

## Bảng kết quả đã xuất (`T-170`, `outputs/results/report-tables-v1.2/`)

`scripts/export_report_tables.py` đã xuất bảng tổng hợp phân loại ảnh mắt CEW held-out, bảng so sánh A/B/C NITYMED held-out và bảng Top-5 quét Giai đoạn 2 trên validation:

| Tệp đã xuất | SHA-256 |
|---|---|
| `outputs/results/report-tables-v1.2/cew_classification_summary.md` | `0d7feed675f25cde316044297926c0de2d717290d5830bf7c662f56ca519ae4c` |
| `outputs/results/report-tables-v1.2/cew_classification_summary.csv` | `347f85b43b8d2e3f26bcfc00c5826eb539a6b833871cc5c35cb1f56262723425` |
| `outputs/results/report-tables-v1.2/abc_comparison.md` | `70e1efb984f53a3d6a5af88edbe4e35b1d266172924ae996851c2a0752456991` |
| `outputs/results/report-tables-v1.2/abc_comparison.csv` | `5287f2f50c7c4c78f8f81baa68da70d49b2c424f8638266cc2948a966bdf9dac` |
| `outputs/results/report-tables-v1.2/sweep_top_k.md` | `7fb493bd53b335b44a17ac3698b8394cc42f5c631367e49c5247b98c6826d843` |
| `outputs/results/report-tables-v1.2/sweep_top_k.csv` | `4c8ca14888fa3b52389366ffc6b44c36e7ba4d328ac1a288e00ef8ccb2b02b9c` |

## Giới hạn và diễn giải trung thực

- **Chú thích AI mù (`v1.2`)**: Mốc thời gian trên tập test held-out được tạo qua `ai_visual_blind_review` (`adjudication=not_applicable`) từ ảnh ghép 1 fps và ảnh phóng 0.25 s, mù hoàn toàn với đầu ra DrowsyAlert/EAR/MAR/pose/PERCLOS. Đây **không** phải đánh giá độc lập của con người hay đối soát lâm sàng/lái xe.
- **Chỉ tách theo clip (`clip-disjoint`)**: NITYMED không có mã người tham gia, nên tập validation và test có thể chung người; kết quả không tuyên bố tổng quát hóa độc lập theo người.
- **Chưa đạt mục tiêu System Accuracy `>= 0.90` & Recall thấp**: Primary 1s-bin System Accuracy (`0.7209`–`0.7476`) và Recall sự kiện (`0.0648` ở A/B, `0.1296` ở C) thấp hơn đáng kể so với mục tiêu nghiên cứu `>= 0.90` và thấp hơn rõ rệt so với mức Recall trên validation (`0.5789`–`0.6316`). Chỉ bài toán phân loại ảnh mắt tĩnh CEW (`0.9080` Accuracy) đạt ngưỡng `>= 0.90`.
- **So sánh tín hiệu phụ A/B/C**: Trên tập held-out, Phương pháp C (`PERCLOS + head pose`) tăng gấp đôi số ca khớp đúng so với A (`14` so với `7`, F1 `0.2154` so với `0.1176`) và thêm `4` báo giả (`8` so với `4`, `16.79` so với `8.40` FA/giờ hợp lệ), trong khi Phương pháp B (`PERCLOS + yawn`) thêm `3` báo giả (`7` so với `4`, F1 `0.1148`) mà không tăng TP (`7`).
- **Thiếu nhãn điều kiện & phạm vi prototype**: Toàn bộ `159` chú thích mang giá trị `unknown` cho `glasses`, `lighting` và `head_movement`. Độ trễ chỉ thống kê trên các sự kiện khớp được (`94`–`101` sự kiện bị bỏ sót). DrowsyAlert vẫn là prototype nghiên cứu tham khảo, không phải thiết bị an toàn hay y tế.
