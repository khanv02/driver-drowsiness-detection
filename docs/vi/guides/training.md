# Quy trình huấn luyện EyeCNN

Trạng thái: Đã hoàn thành huấn luyện trên CEW và một lần đánh giá held-out duy nhất sau khi đóng băng mô hình. Bộ phân loại ảnh đạt mục tiêu Accuracy đặt ra; đây **không** phải kết quả phát hiện buồn ngủ cấp video.

## Môi trường và dữ liệu đầu vào

Cài đặt nhóm dependency huấn luyện đã khóa trong lockfile:

```powershell
uv sync --extra train
```

Đầu vào phải là file `manifest.csv` hợp lệ do bước chuẩn bị dữ liệu Phase 3 sinh ra. Bộ nạp sẽ từ chối manifest thiếu cột chuẩn, sai nhãn/hash/split, trùng đường dẫn, rò rỉ nhóm giữa các split hoặc thiếu một trong hai lớp. Ghi nhận SHA-256 của manifest từ `dataset.json` trước khi huấn luyện.

## Lệnh tái lập huấn luyện

Lệnh huấn luyện cuối cùng:

```powershell
uv run python scripts/train_model.py `
  --manifest data/processed/manifest.csv `
  --checkpoint models/checkpoints/eye_cnn_50.pt `
  --output outputs/results/eye_cnn-training-50 `
  --epochs 50 `
  --batch-size 64 `
  --patience 5 `
  --learning-rate 0.001 `
  --seed 42 `
  --device cpu
```

`models/checkpoints/` và `outputs/results/` là thư mục đầu ra đã bị `.gitignore` bỏ qua. Không commit mô hình đã huấn luyện hoặc kết quả chạy vào Git.

## Hợp đồng mô hình và tiền xử lý cố định

- Lớp nhãn: index `0` là `open`, index `1` là `closed`.
- Đầu vào: vùng cắt mắt BGR được resize về `64 x 64`, chuyển sang RGB CHW `float32` trong `[0, 1]`.
- Kiến trúc mạng: 3 khối Conv/ReLU/MaxPool (`32`, `64`, `128` kênh), adaptive average pooling, dropout `0.3` và tầng linear hai logit.
- Bộ tối ưu: Adam; hàm mất mát: cross entropy.
- Augmentation chỉ áp dụng khi train: hệ số độ sáng `0.8–1.2` và xoay `-8` đến `+8` độ.
- Seed cố định dùng chung cho Python, NumPy, PyTorch, DataLoader xáo trộn và thuật toán tất định của Torch.

## Quy tắc chọn mô hình và artifact xuất ra

Mỗi epoch được đo trên tập validation. Checkpoint chỉ được cập nhật khi validation macro F1 cải thiện chặt chẽ; dừng sớm sau `patience` epoch không cải thiện. Quá trình train không tạo và không đọc tập test.

- `run_config.json`: tham số đầu vào đã phân giải, hash manifest, seed, thiết bị, siêu tham số, số lượng mẫu, augmentation và metric chọn lọc.
- `history.json`: train loss và validation Accuracy / macro F1 theo từng epoch.
- `eye_cnn.pt`: hợp đồng kiến trúc/tiền xử lý, state dict, định danh manifest, seed, epoch được chọn, điểm validation và cấu hình huấn luyện.

Tập test được giữ niêm phong cho tới khi checkpoint và ngưỡng suy luận được đóng băng. Sau khi đóng băng, chạy đánh giá held-out đúng một lần vào thư mục mới:

```powershell
uv run python scripts/evaluate_model.py `
  --manifest data/processed/manifest.csv `
  --checkpoint models/checkpoints/eye_cnn.pt `
  --output outputs/results/eye_cnn-heldout `
  --threshold 0.5 `
  --device auto
```

Script đánh giá kiểm tra checkpoint có đúng là được chọn qua validation trên cùng manifest hay không, ghi lại hash checkpoint/manifest, số lượng mẫu, Accuracy, ma trận nhầm lẫn, Precision/Recall/F1 từng lớp, macro F1 và kiểm tra `Accuracy >= 0.90`. Công cụ từ chối ghi đè `metrics.json` đã tồn tại. Một lần smoke test dữ liệu tổng hợp chỉ chứng minh kết nối kỹ thuật, không phải bằng chứng chất lượng mô hình hay hiệu năng buồn ngủ thực tế.

## Kết quả huấn luyện và đánh giá held-out CEW

Lần chạy validation-only đầu tiên đặt 30 epoch và chọn checkpoint tốt nhất ngay tại epoch 30, vì vậy ngân sách epoch được mở rộng trước khi mở tập test. Lần chạy tất định 50 epoch tái lập chính xác các epoch 1–30, dừng sau epoch 39 và chọn epoch 34.

- Validation Accuracy cuối: `0.877410`.
- Validation macro F1 cuối: `0.877056`.
- Diễn biến huấn luyện: loss tiếp tục giảm sau khi validation ngừng cải thiện; `patience=5` khôi phục checkpoint epoch 34 và ngăn quá khớp thêm.
- Ngưỡng đóng băng: xác suất `closed >= 0.5`; không tìm kiếm ngưỡng trên tập test.
- Số ảnh held-out test: `728` (`376 open`, `352 closed`).
- Held-out Accuracy: **0.907967**; đạt mục tiêu `>= 0.90`.
- Held-out macro F1: **0.907904**.
- Open Precision/Recall/F1: `0.916442 / 0.904255 / 0.910308`.
- Closed Precision/Recall/F1: `0.899160 / 0.911932 / 0.905501`.
- Ma trận nhầm lẫn (hàng `thực tế`, cột `dự đoán`; thứ tự `open`, `closed`):
  `[[340, 36], [31, 321]]`.

Định danh SHA-256 của các artifact:

- Manifest SHA-256: `42ebc450eba138301f13df4cd06736b31dab20b7d2fa55464251ed87c765c58f`.
- Final checkpoint SHA-256: `40f39307be277e61201c303c85dc2542dc81ab6593958f06c85b1a9bf8befd85`.
- Run config SHA-256: `80b3d53f7ec2d76e3202a4a06e69bd079789fe47b09a1eb114369ed0967e9dc5`.
- Training history SHA-256: `e128a7d1cd23bb1f17ff1860dd04e243cbac70aff41610d693c8e8ee722d2bc7`.
- Held-out metrics SHA-256: `ddc1fa1db6b91c9f2e23cd4e14daee6d475aa816c7b9adae06fe4ca72e9699bf`.

Checkpoint và kết quả sinh ra nằm trong các thư mục cục bộ được Git bỏ qua. Nhiễu nguồn miền dữ liệu của CEW và cách nhóm cặp theo tên file vẫn là giới hạn khi suy rộng kết quả.

## Chính sách độ tin cậy khi chạy thực tế

Suy luận CNN được ghi nguồn là `cnn_eye_classifier`; không bao giờ ghi đè định danh `landmark_ear`. Mỗi mắt hợp lệ cho ra xác suất nhắm độc lập. Với mặc định `cnn_threshold: 0.5` và `cnn_uncertainty_margin: 0.1`, xác suất `<= 0.4` được xem là mở chắc chắn, `>= 0.6` là nhắm chắc chắn, còn khoảng giữa là không chắc chắn (`unknown`). Chỉ cần một mắt mở chắc chắn là đủ kết luận quan sát mở; kết luận nhắm cần cả hai mắt nhắm chắc chắn. Trường hợp không chắc chắn hoặc chỉ nhắm một bên được giữ là `unknown`.

Mỗi tóm tắt phiên chạy và mỗi dòng CSV đều ghi rõ nguồn, ngưỡng, biên bất định và SHA-256 checkpoint. Thiếu checkpoint hoặc checkpoint không tương thích sẽ báo lỗi tường minh; ứng dụng không tự chuyển âm thầm về EAR khi đang ghi nhận nhãn CNN.
