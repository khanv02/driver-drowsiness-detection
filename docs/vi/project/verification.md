# Hồ sơ xác minh

Hồ sơ này tách biệt bằng chứng kiểm thử tự động với các kiểm tra phụ thuộc phần cứng/model/dữ liệu chưa khả dụng. Kiểm tra thủ công bị bỏ qua tuyệt đối không được báo cáo là đạt.

## Phase 2 — Đường cơ sở Landmark và PERCLOS

**Ngày:** 2026-10-26
**Nhánh lịch sử:** `phase/2-landmark-perclos`
**Phạm vi:** T-005–T-009 / G2

### Bằng chứng tự động

| Hạng mục | Bằng chứng kiểm thử | Kết quả |
|---|---|---|
| Hợp đồng nguồn webcam/video | Kiểm thử OpenCV Capture giả lập phủ lỗi mở nguồn, EOF video, lỗi đọc camera, dọn tài nguyên, đồng hồ đơn điệu live, media time và FPS dự phòng | Đạt |
| Hợp lệ khuôn mặt và mắt | Fixture landmark phủ sai định dạng, không có mặt, nhiều khuôn mặt, mắt ngoài khung hình/suy biến và tính hợp lệ độc lập từng bên trái/phải | Đạt |
| Trạng thái mắt từ landmark | Kiểm thử nhắm hai mắt, biên bằng ngưỡng, chính sách một mắt lỗi, EAR lỗi/không hữu hạn, định danh nguồn và lý do | Đạt |
| PERCLOS theo timestamp | Chuỗi tính tay phủ khoảng thời gian không đều, cắt cửa sổ trượt, loại trừ `UNKNOWN`/khoảng trống, coverage/readiness, reset khi ngắt quãng, timestamp lỗi và metadata | Đạt |
| Tích hợp baseline | Replay giả lập kết nối frame có timestamp, quan sát mặt, landmark EAR, bộ theo dõi thời gian, quyết định, replay tắt tiếng và xuất CSV | Đạt |

Lệnh chạy từ thư mục gốc repository:

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
.\.venv\Scripts\ruff.exe check src scripts demo tests
```

Kết quả ghi nhận:

- `41 passed, 1 skipped` trong bộ kiểm thử tự động.
- Ruff báo `All checks passed!`.
- 1 test bị bỏ qua là luồng CNN/PyTorch tùy chọn; Phase 2 dùng landmark EAR và không tuyên bố độ chính xác CNN.

### Hành vi Phase 2 đã truy vết

- `FrameSample.source_kind` phân biệt `live_monotonic` và `video_media`.
- Lỗi đọc camera phát sinh lỗi đầu vào và không dùng lại frame cũ; EOF video kết thúc bình thường.
- Không có mặt và nhiều khuôn mặt đều là quan sát không hợp lệ tường minh.
- Mỗi mắt có vùng cắt, khung, EAR và trạng thái hợp lệ độc lập.
- Bằng chứng landmark EAR gắn nguồn là `landmark_ear`.
- Nhắm mắt song phương đòi hỏi cả hai mắt hợp lệ dưới ngưỡng. Một mắt mở hợp lệ đủ kết luận mở; một mắt nhắm khi mắt kia lỗi vẫn giữ `UNKNOWN`.
- PERCLOS tính trên khoảng timestamp hợp lệ, loại trừ `UNKNOWN`/khoảng trống, báo thời gian hợp lệ, coverage, nguồn và biên cửa sổ.
- Replay headless luôn tắt tiếng và xuất loại đầu vào, phương pháp, nguồn mắt, lý do quan sát/mắt, thời gian hợp lệ, coverage, readiness và metadata cửa sổ.

### Kiểm tra thủ công và phụ thuộc tài nguyên

| Kiểm tra | Trạng thái | Lý do / bước tiếp theo |
|---|---|---|
| Bật/tắt/ngắt webcam vật lý | Chưa chạy | Không có phần cứng/yêu cầu nghiệm thu tại thời điểm kiểm tra G2; thực hiện ở `T-018`/`T-028` trên máy demo công bố. |
| Suy luận MediaPipe Face Landmarker thật | Chưa chạy | Lúc kiểm tra G2 chưa tải `models/pretrained/face_landmarker.task`. |
| Replay video ghi sẵn bằng codec thật | Chưa chạy | Chưa có fixture video phi cá nhân được duyệt tại thời điểm G2; `T-024` quản lý bộ video đánh giá. |
| Cảnh báo âm thanh | Chưa chạy | Thuộc Phase 4 `T-017`/`T-018` và cần môi trường âm thanh thật. |

### Kết luận G2

Đường cơ sở landmark/PERCLOS tất định vượt qua các kiểm thử tự động chuẩn, biên, đầu vào lỗi và tích hợp. G2 được thông qua cho phần mã nguồn với các kiểm tra phụ thuộc phần cứng/tài nguyên nêu trên giữ trạng thái mở. Cổng này chỉ xác nhận hành vi triển khai, không chứng minh độ chính xác thực tế, chất lượng model, hiệu quả cảnh báo hay việc đạt mục tiêu `>= 0.90`.

## Phase 3 — Phân loại mắt bằng CNN

**Ngày:** 2026-10-26
**Nhánh lịch sử:** `phase/3-cnn-eye-classification`
**Phạm vi:** T-010–T-014 / G3

### Bằng chứng tự động

| Hạng mục | Bằng chứng | Kết quả |
|---|---|---|
| Thẩm quyền dataset | Ghi nhận bản giải nén CEW chính thức, điều khoản nghiên cứu/phi thương mại, cấu trúc gói, số lượng, nhóm cặp, hash cây đầu vào và manifest; từ chối nguồn Kaggle thiếu giấy phép | Đạt |
| Chuẩn bị dataset | Kiểm thử nhãn, mẫu mơ hồ, ảnh hỏng, trùng lặp chính xác, ánh xạ thư mục/cặp CEW, rò rỉ nhóm, chia tập tất định, schema manifest, hash và xuất xứ | Đạt |
| Huấn luyện | Lần chạy CEW tất định chỉ dùng train/validation, mở rộng ngân sách sau pilot 30 epoch chạm biên, dừng ở epoch 39 và khôi phục epoch 34 | Đạt |
| Metric held-out | Đánh giá đúng một lần checkpoint/manifest/ngưỡng đóng băng trên `728` ảnh; ghi Accuracy, ma trận nhầm lẫn và Precision/Recall/F1 từng lớp | Đạt; Accuracy `0.907967` |
| Suy luận CNN | Kiểm thử xác suất từng mắt, vùng bất định, quy tắc hai mắt, vùng cắt lỗi/thiếu, lỗi checkpoint, định danh nguồn tường minh và xuất xứ CSV runtime | Đạt |

Lệnh chạy từ thư mục gốc:

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q
.\.venv\Scripts\python.exe -m ruff check src scripts demo tests
```

Kết quả ghi nhận:

- `79 passed` toàn bộ kiểm thử tự động.
- Ruff báo `All checks passed!`.
- Chuẩn bị CEW xác minh `4.846` vùng mắt đọc được và `2.423` nhóm cặp.
- Kiểm tra `.gitignore` xác nhận dữ liệu thô, checkpoint và kết quả sinh ra nằm ngoài Git.

### Các luồng mã đã hoàn thành

- Lưu mã băm của gói CEW tải thủ công mà không tự động tải hoặc giải nén.
- Sinh manifest train/validation/test tách theo nhóm tất định, kèm hash nguồn/đã xử lý, thống kê chia lớp, biến đổi và cảnh báo ranh giới danh tính.
- Huấn luyện chỉ dùng train/validation và chọn checkpoint hoàn toàn theo validation macro F1.
- Đánh giá held-out xác minh đúng danh tính checkpoint/manifest, ghi ngưỡng đóng băng, từ chối ghi đè kết quả và xuất đầy đủ metric tổng hợp.
- Bằng chứng CNN runtime mang tên `cnn_eye_classifier`, giữ xác suất từng mắt có thể `null`, giữ `UNKNOWN` khi bất định hoặc chỉ nhắm một bên, đồng thời ghi ngưỡng, biên bất định và SHA-256 checkpoint. Bằng chứng landmark vẫn giữ tên riêng `landmark_ear`.

### Bằng chứng trên dữ liệu thật

| Bằng chứng | Kết quả |
|---|---|
| Manifest | SHA-256 `42ebc450eba138301f13df4cd06736b31dab20b7d2fa55464251ed87c765c58f`; train `3.392`, validation `726`, test `728` |
| Checkpoint được chọn | Epoch `34`; validation Accuracy `0.877410`; macro F1 `0.877056`; SHA-256 `40f39307be277e61201c303c85dc2542dc81ab6593958f06c85b1a9bf8befd85` |
| Ma trận nhầm lẫn held-out | `[[340, 36], [31, 321]]` (hàng thực tế `open`/`closed`, cột dự đoán `open`/`closed`) |
| Phân loại held-out | Accuracy `0.907967`; macro F1 `0.907904`; open F1 `0.910308`; closed F1 `0.905501` |
| Mục tiêu Accuracy yêu cầu | Đạt mục tiêu `>= 0.90` |

### Kết luận G3

G3 **đạt**. Toàn bộ task cha và task con Phase 3 đã hoàn tất, checkpoint CEW tái lập được đang lưu cục bộ và lượt đánh giá held-out duy nhất đạt mục tiêu Accuracy ảnh. Kết quả này chỉ phản ánh bài toán phân loại ảnh mắt mở/nhắm trên CEW; không chứng minh năng lực phát hiện buồn ngủ trên video, độ trễ cảnh báo, an toàn lái xe hay tổng quát hóa trong xe thật.

## Phase 4 — Cảnh báo buồn ngủ thời gian thực

**Ngày:** 2026-10-26
**Nhánh lịch sử:** `phase/4-realtime-alert`
**Phạm vi:** T-015–T-018 / G4

### Bằng chứng tự động và headless

| Hạng mục | Bằng chứng | Kết quả |
|---|---|---|
| Quy tắc quyết định | Kiểm thử giá trị biên, khởi động, bằng chứng `UNKNOWN`, nhắm mắt kéo dài, PERCLOS và đầu vào lỗi | Đạt |
| Hợp đồng overlay | Kiểm thử sinh dòng chữ thuần túy phủ trạng thái, lý do, nguồn/quan sát, readiness/coverage, thông báo tham khảo và phím điều khiển | Đạt |
| Bộ điều khiển âm thanh | Kiểm thử giả lập lần cảnh báo đầu, biên cooldown, phục hồi, cảnh báo lại, mute, thiếu file âm thanh, lỗi phát và dọn tài nguyên | Đạt |
| Tích hợp live | Đầu vào live giả lập đi qua `UNKNOWN`, `NORMAL`, `ALERT`, mute, lỗi đọc camera và dọn tài nguyên | Đạt |
| Tích hợp CLI | Kiểm thử truyền/từ chối tham số và metadata nguồn, checkpoint, âm thanh | Đạt |
| Model khuôn mặt | MediaPipe nạp file asset đã tải và trả về `No face` đúng kỳ vọng trên frame trống | Đạt |
| Smoke test camera thật | Camera 0 xử lý 5 frame CNN trực tiếp ở chế độ tắt tiếng/headless; ghi nhận loại đầu vào, hash checkpoint và chính sách âm thanh | Đạt (chỉ capture) |

Lệnh smoke test camera thật:

```powershell
uv run drowsyalert --camera 0 --eye-backend cnn --checkpoint models/checkpoints/eye_cnn.pt --headless --mute --max-frames 5
```

Metadata ghi nhận: `5` frame, `live_monotonic`, `cnn_eye_classifier`, checkpoint SHA-256 `40f39307be277e61201c303c85dc2542dc81ab6593958f06c85b1a9bf8befd85`, chính sách âm thanh `muted`, `0` lỗi phát. Không có frame hay video nào được lưu.

Lệnh xác minh đầy đủ ở Phase 4:

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q
uv run ruff check src scripts demo tests
```

Kết quả ghi nhận: `112 passed` và `All checks passed!`. Khi chạy đồng thời, `uv run pytest` từng gặp lỗi Windows `uv trampoline failed to canonicalize script path`, nên bộ test được chạy trực tiếp bằng Python trong `.venv`.

### Checklist nghiệm thu webcam và âm thanh thật (`T-018`)

Chạy từ thư mục gốc trong môi trường trong nhà cố định, an toàn; tuyệt đối không thử khi đang lái xe. Cửa sổ hiển thị có thể chiếu hình ảnh cá nhân nhưng ứng dụng không lưu frame webcam. Đóng các ứng dụng khác đang chiếm camera trước khi chạy.

1. Khởi chạy luồng CNN có cửa sổ hiển thị ở chế độ tắt tiếng:
   `uv run drowsyalert --camera 0 --eye-backend cnn --checkpoint models/checkpoints/eye_cnn.pt --mute`.
2. Xác nhận cửa sổ hiển thị trạng thái/lý do, nguồn/trạng thái mắt, thời gian nhắm mắt, readiness hoặc PERCLOS, thông báo prototype và phím dừng `Q/Esc`.
3. Mở hai mắt bình thường và ghi nhận trạng thái: trong lúc cửa sổ khởi động cho phép `UNKNOWN`; sau khi đủ coverage hợp lệ trạng thái ổn định phải là `NORMAL`.
4. Nhắm hai mắt liên tục ít nhất 2 giây trong tư thế ngồi an toàn; xác nhận chuyển sang `ALERT` kèm lý do nhắm mắt kéo dài; mở mắt lại và xác nhận phục hồi.
5. Nhấn `Q` hoặc `Esc` và xác nhận thoát sạch.
6. Chạy lại không có `--mute`, giảm nhỏ âm lượng máy trước, lặp lại bước 4; xác nhận phát một cảnh báo âm thanh và không làm treo/khựng video.
7. Kiểm tra mất camera tùy chọn: khi đang chạy chế độ tắt tiếng, vô hiệu hóa/ngắt camera nếu an toàn cho thiết bị và xác nhận thông báo lỗi đọc rõ ràng rồi thoát sạch; không đánh dấu mục này nếu chưa thực hiện.

Mẫu ghi bằng chứng (chỉ điền từ quan sát trực tiếp):

| Trường | Quan sát |
|---|---|
| Ngày / người kiểm tra | Chờ (bị chặn bởi phần cứng camera laptop hỏng) |
| Chỉ số và mô tả camera | Chờ |
| Backend và hash checkpoint | `cnn_eye_classifier`; `40f39307be277e61201c303c85dc2542dc81ab6593958f06c85b1a9bf8befd85` |
| Hiển thị `UNKNOWN` / lý do | Chờ |
| Hiển thị `NORMAL` / lý do | Chờ |
| Hiển thị `ALERT` / lý do | Chờ |
| Phục hồi về không cảnh báo | Chờ |
| Cảnh báo âm thanh không gây khựng | Chờ |
| Thoát sạch bằng `Q` / `Esc` | Chờ |
| Kết quả mất camera (tùy chọn) | Chưa thực hiện |
| Ghi chú / lỗi | Lần chạy live camera 0 thoát sạch nhưng camera laptop hỏng nên chưa kiểm chứng được tương tác người thật |

### Trạng thái G4

Các kiểm tra tự động về quyết định, overlay, bộ điều khiển âm thanh, luồng live, CLI, nạp asset và capture 5 frame camera đều đạt. Nghiệm thu G4 cuối vẫn **đang chờ / bị chặn bởi phần cứng** vì chuyển trạng thái hiển thị và phát loa thật cần người kiểm tra trực tiếp xác nhận. Smoke test headless không thay thế cho bằng chứng hiển thị hay âm thanh. Kiểm tra ranh giới `.gitignore` đạt: model tải về, checkpoint đã train, dữ liệu CEW và kết quả sinh ra đều nằm ngoài Git.

## Phase 5 — Tính năng nghiên cứu bổ sung

**Ngày:** 2026-10-26
**Nhánh lịch sử:** `phase/5-additional-research-features`
**Phạm vi:** T-019–T-022 / G5

### Bằng chứng tự động

| Hạng mục | Bằng chứng | Kết quả |
|---|---|---|
| Bằng chứng ngáp | Kiểm tra hình học/hữu hạn/chiều rộng MAR; biên tỷ lệ và thời lượng chính xác; một sự kiện mỗi lần mở liên tục; đóng miệng, khoảng trống, quan sát lỗi và hết hạn trong cửa sổ trượt | Đạt |
| Bằng chứng tư thế đầu | Kiểm tra đầu vào PnP; quy ước pitch dương; ghi nhận tham chiếu cố định và lấy gốc đầu tiên hợp lệ; biên góc/thời lượng chính xác; reset khi lỗi tư thế hoặc quá khoảng trống | Đạt |
| Cô lập phương pháp | A bỏ qua tín hiệu phụ; B chỉ dùng bằng chứng ngáp hợp lệ; C chỉ dùng bằng chứng tư thế đầu hợp lệ; các tham số PERCLOS dùng chung có giá trị tuần tự hóa bằng nhau | Đạt |
| Xử lý `UNKNOWN` | Khi tín hiệu phụ bắt buộc của B hoặc C không khả dụng trong vùng PERCLOS kết hợp, quyết định trả `UNKNOWN`, không trả `NORMAL` thiếu căn cứ | Đạt |
| Hồ sơ thí nghiệm | Định danh có phiên bản/tất định, hash cấu hình, vòng lặp JSON, trường CSV ổn định, trạng thái hoàn thành/lỗi và từ chối ghi đè | Đạt |
| Quyền riêng tư/xuất xứ | Từ chối trường frame thô; định danh video mặc định theo hash nội dung; báo thiếu ID dataset/split/mã nguồn tường minh; đường dẫn riêng tư/sinh tự động vẫn bị gitignore | Đạt |

Lệnh xác minh:

```powershell
uv sync --extra train
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q
uv run ruff check src scripts demo tests
git check-ignore -v outputs/results/phase5-run.json outputs/logs/phase5.csv `
  data/private/participant.mp4 models/checkpoints/private.pt
```

Kết quả ghi nhận: `143 passed` trong `26.56s` và Ruff báo `All checks passed!`. Lần thu thập test đầu tiên phát hiện môi trường thiếu nhóm `train` (`scikit-learn`), đã cài lại bằng `uv sync --extra train`; một fixture cũ truyền số đếm phụ thiếu cờ hợp lệ đã được sửa đúng hợp đồng và toàn bộ bộ test đạt.

Kiểm tra ignore khớp cả bốn đường dẫn riêng tư/sinh tự động mẫu. Trong `data/`, `models/` và `outputs/` chỉ theo dõi tài liệu hoặc `.gitkeep`.

### Trạng thái G5

Hành vi phần mềm Phase 5 và bằng chứng nghiệm thu tự động **đạt**. `T-019`, `T-020`, `T-021` và toàn bộ task con `T-022` đã hoàn thành. Các giá trị ngưỡng ngáp/tư thế đầu vẫn là mặc định khởi tạo và phải được chọn trên validation rồi đóng băng theo protocol Phase 6 trước mọi so sánh trên held-out.

Nghiệm thu phần mềm G5 **đạt**. Hợp đồng schema, xuất log và tích hợp headless của `T-022` không phụ thuộc kiểm tra webcam/âm thanh thật. Kiểm tra webcam/loa trực tiếp vẫn tách riêng ở `T-018`/`G4`.

## Phase 6 — Nền tảng đánh giá thực nghiệm

**Ngày:** 2026-10-26
**Nhánh lịch sử:** `phase/6-experimental-evaluation`
**Trạng thái:** Protocol v1.1 và split `clip-disjoint` 38 clip đã được duyệt; toàn bộ 12 bản chú thích validation và baseline validation 36 lượt chạy A/B/C đầu tiên đã được ghi nhận. Xác minh manifest test cuối, đóng băng ngưỡng sau validation, review độc lập 26 clip held-out và chạy chấm điểm held-out A/B/C vẫn đang mở. Do không có ánh xạ người tham gia, nghiên cứu phải công bố nguy cơ trùng người giữa validation và test.

Bằng chứng chuẩn bị đã hoàn thành:

- Kiểm toán các nguồn video thời gian ứng viên và tồn kho cục bộ mà không tự tải hay tuyên bố sở hữu bộ dữ liệu chưa phép.
- Protocol `drowsyalert-video-eval-v1.1` đóng băng kiểm soát A/B/C, nhãn tham chiếu `microsleep` độc lập, báo cáo `yawn` phụ riêng, tách biệt tập, cửa sổ khớp `-1/+2s`, độ trễ, báo động giả, độ phủ `UNKNOWN`, System Accuracy ô 1 giây, phân tầng điều kiện, quyền riêng tư, chọn ngưỡng chỉ trên validation và không thu hình tình nguyện viên.
- Bộ nạp CSV chú thích chặt chẽ kiểm tra biên media hữu hạn, trạng thái đối soát cuối, giá trị nhãn/điều kiện hợp lệ, định danh clip ổn định, trùng lặp, nhãn vòng lặp theo detector và rò rỉ người/phiên mà không lưu pixel frame.
- Các hàm metric tham số hóa kiểm tra khoảng thời gian và tính khớp 1-1 theo trình tự thời gian, TP/FP/FN sự kiện, precision/recall/F1, báo giả mỗi giờ hợp lệ, phân phối độ trễ có dấu, số bỏ sót và độ phủ quan sát. Không có dung sai mặc định ngầm định.
- Cây thư mục NITYMED HDTV720 có `126` video giải mã hợp lệ kèm manifest hash/metadata cục bộ. Sai lệch số lượng trên trang gốc, ngoại lệ 24 FPS, việc thiếu nhãn thời gian và thiếu ánh xạ người đều đã được ghi nhận.
- Công cụ worklist/review cục bộ ghi khoảng sự kiện theo media time do người quan sát, từ chối nhãn phụ thuộc detector và chặn xuất chính thức cho tới khi metadata thỏa hợp đồng chặt chẽ.
- System Accuracy ô cố định giữ `UNKNOWN` trong mẫu số chính và báo cáo riêng Accuracy phần quan sát được kèm độ phủ.
- Trình đánh giá kết nối chú thích và bản ghi chạy thành các mục tách biệt cho sự kiện, độ trễ, độ phủ, lỗi quan sát, điều kiện và thời gian xử lý.
- Trình chạy batch có khả năng nối tiếp cố định cùng tập clip, nguồn `landmark_ear`, cấu hình chung, định danh dữ liệu/split/cấu hình/mã nguồn và ép chạy headless/mute trên cả A/B/C. Từ chối ghi đè đầu ra xung đột và bắt buộc phương pháp C có tham chiếu tư thế đầu dạng số đã đóng băng.

Lệnh xác minh tại mốc nền tảng Phase 6:

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q
uv run ruff check src scripts demo tests
```

Kết quả ghi nhận sau khi thêm split/worklist v1.1: `219 passed` trong `26.27s` và Ruff báo `All checks passed!`.

### Điểm kiểm soát pilot 4 clip

Sau khi chủ dự án review độc lập, manifest chú thích pilot ghi nhận `9` khoảng sự kiện trên `4` clip validation. `12` lượt replay headless/muted cho A/B/C hoàn thành không lỗi và trình đánh giá tính lại bảng so sánh từ bản ghi thô. Toàn bộ mã hash, số đếm, số đo pilot, chuẩn hóa và giới hạn được ghi tại [pilot-evaluation.md](../research/pilot-evaluation.md). Điều này đóng `T-145` và `T-026`, không đóng `T-024`/`T-139` hay `T-027`.

### Split đóng băng 38 clip (`v1.1`)

Bản sửa đổi v1.1 thay cổng tách theo người chưa khả dụng bằng nghiên cứu `clip-disjoint` có công bố giới hạn. Split tất định (`seed=42`) gồm toàn bộ `19` clip microsleep và `19` clip yawning chọn lọc: validation `6+6` và test `13+13`. Bốn clip pilot đã xem được khóa vào validation. Validation cân bằng giới tính theo từng phân loại; test yawning gồm `7 nữ / 6 nam` còn test microsleep giữ phần dư bắt buộc `5 nữ / 8 nam`.

Định danh split chuẩn là `2e4e0ea7eb2e529ea2db2f692444768a4de91023d9ce29829bcbdab911cbd047`. Không có `clip_id` hay hash nội dung nào đi qua hai phân vùng. Chi tiết thành viên, hash và giới hạn rò rỉ nằm tại [evaluation-split-v1.1.md](../research/evaluation-split-v1.1.md). Toàn bộ `12` clip validation đã được review; `26` clip test held-out vẫn nằm trong 7 batch chờ.

### Baseline validation 12 clip

Lượt replay validation đầy đủ đầu tiên dùng cấu hình có tham chiếu số tại commit `c6d89884bfc3828d15a9951112d8735867a3339a`. Tất cả `36` bản ghi A/B/C headless/muted hoàn thành không lỗi. Bảng so sánh gồm `19` sự kiện microsleep được review trên `939.72` giây hợp lệ: cả A/B/C đều cho `TP=5`, `FP=28`, `FN=14`, `F1=0.1923`; primary system accuracy đạt `0.2860` (A, C) và `0.2701` (B). Độ phủ quan sát chỉ đạt `0.6299` do giai đoạn khởi động `30s` tạo ra khoảng `335.24` giây `UNKNOWN`. Chi tiết số liệu và quyết định tinh chỉnh có giới hạn trên validation nằm tại [validation-evaluation-v1.1.md](../research/validation-evaluation-v1.1.md).

## Phase 7 — Chuẩn bị hồi quy đa nền tảng

**Ngày:** 2026-10-27
**Nhánh lịch sử:** `phase/7-final-validation-delivery`

Điểm kiểm soát này chuẩn bị hạ tầng hồi quy cuối mà không tuyên bố `T-028` hay `G7` đã xong. CI cài đặt đầy đủ nhóm `train` trên cả Ubuntu và Windows để các test CNN/huấn luyện không bị âm thầm bỏ qua, gọi `python -m pytest -p no:cacheprovider` nhằm tránh lỗi trampoline trên Windows và dựng gói `.tar.gz`/`.whl` trên Ubuntu (không đăng tải hay phát hành).

Lệnh xác minh cục bộ trên Windows:

```powershell
uv sync --locked --extra train
uv run ruff check src scripts demo tests
uv run python -m pytest -p no:cacheprovider -q
uv build
```

Kết quả ghi nhận lúc đó:

- Ruff: `All checks passed!`.
- Pytest: `219 passed in 130.30s` khi đã cài đầy đủ dependency `train`.
- Build: tạo thành công `dist/drowsyalert-0.2.0.tar.gz` và `dist/drowsyalert-0.2.0-py3-none-any.whl`.
- GitHub Actions run [`40530008620`](https://github.com/khanv02/driver-drowsiness-detection/actions/runs/40530008620) (`Quality (windows-latest)`, `Quality (ubuntu-latest)` và `Build distribution`) đều đạt cho commit `2ea55df`.

## Ảnh chụp xác minh hiện tại (Sau held-out G6 v1.2 & hồi quy Phase 7)

**Ngày:** 2026-12-18
**Nhánh:** `main`
**Phạm vi:** Đóng băng `T-158`, chú thích AI mù v1.2 `T-159`/`T-139`/`T-024`, chạy held-out A/B/C `T-149`/`T-027`, xuất bảng `T-170`, `T-165`–`T-171`, lần thử phần cứng `T-018`, giữ mở `T-031`

- **Kiểm thử tự động (`.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q`):** `244 passed` trên `26` file test, bao gồm `test_result_export.py` và `test_experiment_replay.py`.
- **Lint (`uv run ruff check src scripts demo tests`):** `All checks passed!`.
- **Build gói (`uv build`, `T-165`):** Tạo thành công `dist/drowsyalert-0.2.0.tar.gz` và `dist/drowsyalert-0.2.0-py3-none-any.whl` (`dist/` vẫn bị gitignore).
- **Quét & pilot trên validation (`T-157`, `T-148`, đã đóng băng `T-158`):** Hoàn tất quét replay 2 giai đoạn trên validation (`150` cấu hình Giai đoạn 1 + `144` cấu hình Giai đoạn 2 -> `cfg-2968adb87a17c8fd`) và xác minh số liệu pilot (`coverage=0.8591`, primary accuracy `0.7828` A/C và `0.7722` B). Đã được chủ dự án đóng băng ngày 2026-12-18 (`configs/evaluation-v1.1.yaml`, SHA-256 tệp `4b945e494cf544f0af31d047603d88519b3bd823726e0193f4b30eff65a845ba`, chuẩn hóa `2968adb87a17c8fd0d911f472ad16f3e70342315f198c7352c058feef961df1f`).
- **Đánh giá held-out NITYMED A/B/C (`T-159`, `T-139`, `T-149`, `T-027`, Protocol v1.2):** Theo Sửa đổi Protocol v1.2 được chủ dự án phê duyệt (`ai_visual_blind_review`, `adjudication=not_applicable` — không phải đánh giá độc lập của con người), `26` clip test held-out (`159` sự kiện trên `25/26` clip: `108` `microsleep`, `51` `yawn`; `test-annotations-v1.2-ai-blind.csv` SHA-256 `fa6860b70d639f00aae34baeae64a54a44e29d8c92b428dea7d62e7efd43b77f`) hoàn thành `78/78` lượt chạy (`comparison.json` SHA-256 `93d47c451d2d300c5471a128c3ca6d83b0cdbf614e79b882e3790a6a7038f5a5`) ở coverage `0.8525`: Phương pháp A (`TP=7, FP=4, FN=101`, `F1=0.1176`, `8.40` FA/giờ hợp lệ, độ trễ TB `1.624 s`, primary sysAcc `0.7476`, `25.20 ms/frame`), Phương pháp B (`TP=7, FP=7, FN=101`, `F1=0.1148`, `14.70` FA/giờ hợp lệ, độ trễ TB `1.624 s`, primary sysAcc `0.7209`, `11.93 ms/frame`), Phương pháp C (`TP=14, FP=8, FN=94`, `F1=0.2154`, `16.79` FA/giờ hợp lệ, độ trễ TB `1.524 s`, primary sysAcc `0.7472`, `11.86 ms/frame`). Bảng xuất (`T-170`) lưu tại `outputs/results/report-tables-v1.2/`. Xem [heldout-evaluation-v1.2.md](../research/heldout-evaluation-v1.2.md).
- **Kiểm tra webcam & loa thật (`T-018` — ĐANG MỞ / CHẶN PHẦN CỨNG):** Phiên live camera `0` chạy và thoát sạch (`frames: 7504`, `play_count: 0`), nhưng không thể hoàn tất nghiệm thu hình ảnh/âm thanh do phần cứng camera laptop bị hỏng (`T-018` giữ mở/chặn phần cứng).
- **Hạng mục Phase 7 còn lại (`T-031` — ĐANG MỞ):** Báo cáo cuối 35–45 trang và slide thuyết trình vẫn đang mở.
