# Kiểm toán môi trường

**Ngày kiểm toán:** 2026-10-26
**Phạm vi:** T-002 / T-032–T-035
**Trạng thái:** Kiểm kê môi trường và tài nguyên ở chế độ chỉ đọc; chưa cài thêm dependency, tải model, tải dataset, thu webcam hay chạy test ứng dụng tại thời điểm kiểm kê gốc.

## Môi trường chạy và nền tảng

| Hạng mục | Giá trị ghi nhận | Lệnh tái lập |
|---|---|---|
| Host Python | CPython 3.12.11 | `python --version` và `python -c "import platform; print(platform.python_implementation())"` |
| Python trong `.venv` | 3.12.14 | `.venv\Scripts\python.exe --version` |
| `uv` | 0.12.10 | `uv --version` |
| Hệ điều hành | Windows 11 | `python -c "import platform; print(platform.system(), platform.release())"` |
| Kiến trúc | AMD64 | `python -c "import platform; print(platform.machine())"` |

Phiên bản Python ghi nhận thỏa mãn khoảng `>=3.12,<3.15` khai báo trong `pyproject.toml`. Bản kiểm toán cố ý lược bỏ tên máy, tên tài khoản, số serial phần cứng và các định danh không cần thiết của máy.

## Trạng thái dependency và lockfile

- `pyproject.toml` và `uv.lock` nằm ở thư mục gốc repository.
- `uv lock --check --offline` phân giải thành công `64` gói đã khóa khi đặt `UV_CACHE_DIR` trỏ tới thư mục `.uv-cache` cục bộ (đã gitignore).
- Cache `uv` toàn cục mặc định không truy cập được trong môi trường quản lý do bị từ chối quyền. Đây là giới hạn môi trường thực thi, không phải lỗi của lockfile.
- `.venv` tại thời điểm kiểm kê import được OpenCV, MediaPipe, Pillow, Matplotlib, pytest và Ruff.
- `.venv` lúc đó chưa có PyTorch và scikit-learn, nên môi trường huấn luyện CNN chưa hoàn chỉnh. Chỉ cài nhóm `cnn` hoặc `train` sau khi điều kiện dataset và huấn luyện được duyệt.

Kiểm tra lại đồ thị phụ thuộc đã khóa không cần mạng:

```powershell
$env:UV_CACHE_DIR = (Join-Path (Resolve-Path '.').Path '.uv-cache')
uv lock --check --offline
```

Kiểm tra lại các module tùy chọn:

```powershell
.\.venv\Scripts\python.exe -c "import importlib.util; names=['torch','PIL','sklearn','matplotlib','pytest','ruff']; [print(n, importlib.util.find_spec(n) is not None) for n in names]"
```

## Tài nguyên cục bộ và fixture

| Vị trí | Ghi nhận lúc kiểm kê | Ảnh hưởng tới mức sẵn sàng |
|---|---|---|
| `data/` | Chỉ có tài liệu/giữ chỗ; chưa có mẫu dataset | Chưa thể chuẩn bị/huấn luyện CNN và đánh giá held-out |
| `models/` | Chỉ có tài liệu/giữ chỗ; chưa có Face Landmarker hoặc checkpoint CNN | Chưa thể suy luận landmark hoặc CNN từ webcam/video |
| `demo/` | Có `demo/app.py`; chưa có fixture video phi cá nhân | Cần fixture được phép để tái lập kiểm thử video |

Không có bản ghi cá nhân hay dataset hạn chế nào được kiểm tra hoặc tạo ra. Tính khả dụng dataset, giấy phép, nhãn, nhóm người/phiên và chú thích thời gian vẫn là điều kiện tiên quyết nghiên cứu tại thời điểm kiểm kê.

## Điểm kiểm soát Git baseline

- Nhánh đang đứng lúc kiểm toán: `master`.
- Worktree có sẵn tái cấu trúc lớn chưa commit, gồm các file dự án ở gốc và việc gỡ bỏ đường dẫn `my-project` cũ.
- Theo chính sách nhánh đã duyệt, không tạo chuỗi nhánh feature/task cho tới khi rà soát và lưu baseline thành checkpoint rõ ràng.
- Bản kiểm toán không mặc nhiên coi các thay đổi có sẵn đó là đúng hoặc hoàn chỉnh.

**Giải quyết checkpoint:** Sau khi chủ dự án duyệt, phần chuyển bố cục gốc đã được kiểm tra lỗi khoảng trắng, mẫu khóa bí mật, đường dẫn riêng tư/sinh tự động và blob lớn hơn 1 MiB. Baseline đã rà soát được commit tại `3f717de` trên `checkpoint/root-layout`; `feature/001-drowsyalert` được tạo từ commit đó và `master` giữ nguyên.

## Kết luận T-002

Môi trường phát triển Python/OpenCV/MediaPipe nền tảng đã sẵn sàng và lockfile phân giải được offline. Môi trường huấn luyện CNN lúc kiểm kê chưa sẵn sàng do thiếu PyTorch/scikit-learn và chưa có dataset được duyệt. Chạy end-to-end landmark hoặc CNN cũng bị chặn bởi việc chưa có file model cục bộ và fixture video hợp lệ. Đây là các điều kiện tiên quyết được ghi nhận, không phải kết quả triển khai hay đánh giá thành công.

## Rà soát dependency và bố cục dự án (T-003)

Bố cục gốc khớp với kế hoạch đã duyệt: mã gói nằm trong `src/drowsyalert/`, wrapper lệnh trong `scripts/`, kiểm thử trong `tests/`, còn dữ liệu/model/đầu ra tách khỏi mã nguồn theo dõi. Entry point CLI và Hatch build target trong `pyproject.toml` trỏ đúng vào cùng cấu trúc gói này.

Các dependency khai báo đều có vai trò gắn với yêu cầu:

| Nhóm dependency | Gói khai báo | Trách nhiệm ghi nhận | Kết luận rà soát |
|---|---|---|---|
| Runtime | NumPy, OpenCV, MediaPipe, PyYAML | Hình học/kiểu dữ liệu, video và crop, landmark khuôn mặt, cấu hình YAML | Giữ nguyên |
| Extra `cnn` | PyTorch | Suy luận CNN tùy chọn | Giữ tùy chọn và nạp lười (`lazy load`) |
| Extra `train` | PyTorch, Pillow, scikit-learn, Matplotlib | Huấn luyện, chuẩn bị dữ liệu, metric, biểu đồ | Giữ ngoài runtime cơ bản |
| Development | pytest, Ruff | Kiểm thử tự động và lint | Giữ nguyên |

Không có thay đổi dependency hay bố cục nào được đề xuất thêm ở Phase 1. Các khoảng trống triển khai lúc bấy giờ là đầu việc đã nằm trong các phase tiếp theo:

- `src/drowsyalert/experiments/` mới chỉ có file đánh dấu gói; trình chạy thí nghiệm và metric nằm ở T-022/T-025.
- Chưa đầy đủ các module test nguồn, pipeline, quyết định, suy luận CNN và metric thí nghiệm theo kế hoạch.
- Chưa cài PyTorch và scikit-learn trong `.venv`; chờ bước duyệt CNN/dữ liệu.
- Chưa có file model, checkpoint CNN, dataset được duyệt và fixture video phi cá nhân.
- Một số file README hướng người dùng lúc đó mới có tiếng Việt trong khi Nguyên tắc VII của Hiến chương yêu cầu tài liệu tiếng Anh nhất quán. Đây là mục cần đồng bộ tài liệu trước bàn giao cuối, không làm đổi kiến trúc hay dependency.
- Các giá trị trong `configs/config.yaml` là mặc định tạm thời và chưa có hồ sơ nguồn gốc thí nghiệm cho tới khi hoàn thành phần run record.

Các quy ước Phase 1 được lưu trong [development-conventions.md](development-conventions.md). Baseline Git vẫn cần một checkpoint đã rà soát trước khi tách nhánh tính năng/task.

## Cập nhật tài nguyên ở Phase 4

**Ngày cập nhật:** 2026-10-26

Mục này ghi lại các tài nguyên đã tải về hoặc tạo ra sau cuộc kiểm toán chỉ đọc Phase 1 ở trên và không làm thay đổi các ghi nhận lịch sử của cuộc kiểm toán đó.

| Tài nguyên | Bằng chứng cục bộ | Xuất xứ / mức sẵn sàng |
|---|---|---|
| MediaPipe Face Landmarker | `models/pretrained/face_landmarker.task`; `3.758.596` byte; SHA-256 `64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff` | Tải bởi `drowsyalert --download-model` từ URL Google Cloud Storage cấu hình sẵn của MediaPipe (`face_landmarker/float16/latest/face_landmarker.task`). Đã kiểm chứng nạp thành công bằng MediaPipe và trả về `No face` đúng kỳ vọng trên frame trống tổng hợp. |
| Checkpoint CEW EyeCNN | `models/checkpoints/eye_cnn.pt`; SHA-256 `40f39307be277e61201c303c85dc2542dc81ab6593958f06c85b1a9bf8befd85` | Huấn luyện cục bộ và chọn bằng validation ở Phase 3; đạt Accuracy held-out CEW `0.907967`. |

Cả hai file đều nằm ngoài Git. Do URL của Face Landmarker dùng nhãn `latest`, khả năng tái lập phụ thuộc vào mã SHA-256 đã ghi nhận thay vì mặc định mọi lần tải sau đều cho cùng nội dung byte.
