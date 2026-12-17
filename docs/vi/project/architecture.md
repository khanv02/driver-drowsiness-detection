# Kiến trúc DrowsyAlert

Tài liệu này mô tả ranh giới thư mục hiện tại và luồng dữ liệu của hệ thống. Thư mục gốc repository là không gian làm việc của ứng dụng Python và Spec Kit. Mã nguồn ứng dụng, tài liệu nghiên cứu và đặc tả dùng chung thư mục gốc với các cây thư mục tách biệt rõ ràng.

## Bố cục ứng dụng

```text
repository-root/
├── pyproject.toml, uv.lock       # gói Python, dependency và lockfile môi trường
├── configs/                      # cấu hình YAML chạy thực thi và đánh giá
├── src/drowsyalert/               # mã nguồn ứng dụng tái sử dụng
│   ├── main.py                   # entry point CLI gọn nhẹ
│   ├── types.py                  # bản ghi quan sát/kết quả dùng chung
│   ├── detection/                # bộ phát hiện khuôn mặt và adapter landmark
│   ├── features/                 # hình học EAR/MAR, đặc trưng thời gian, tín hiệu phụ
│   ├── models/                   # backend trạng thái mắt, CNN, huấn luyện và chuẩn bị dữ liệu
│   ├── pipeline/                 # nguồn video, điều phối, quyết định và cảnh báo
│   ├── experiments/              # mã chạy thí nghiệm, replay và xuất bảng so sánh
│   ├── utils/                    # cấu hình, file helper và overlay hiển thị
│   └── assets/                   # tài nguyên đóng gói kèm ứng dụng (alert.wav)
├── scripts/                      # lệnh wrapper chuẩn bị dữ liệu, tải model, train và export
├── demo/                         # entry point demo
├── tests/                        # kiểm thử tự động cho gói
├── data/                         # dữ liệu cục bộ (raw, processed, volunteer — gitignore)
├── models/                       # model tải về và checkpoint cục bộ (gitignore)
├── outputs/                      # kết quả, biểu đồ và log sinh tự động (gitignore)
├── docs/                         # mục lục tài liệu song ngữ (en/, vi/)
│   ├── en/                       # cây tài liệu tiếng Anh
│   │   ├── project/              # kiến trúc, quy ước và xác minh
│   │   ├── guides/               # hướng dẫn vận hành và huấn luyện
│   │   └── research/             # dataset, protocol, metric và kết quả
│   └── vi/                       # cây tài liệu tiếng Việt & tài liệu gốc Đề tài 12
└── specs/                        # đặc tả, plan và tasks cục bộ (bị Git bỏ qua)
```

`src/drowsyalert/models/` chứa mã nguồn Python, còn thư mục `models/` ở cấp gốc chỉ chứa file model tải về và checkpoint. Giữ hai tên này tách biệt theo đường dẫn giúp tránh lẫn mã thực thi với trọng số bên thứ ba hoặc file sinh tự động. Tương tự, `src/drowsyalert/experiments/` chứa mã thí nghiệm được theo dõi trong Git, còn `outputs/` chứa artifact sinh ra.

## Trách nhiệm module và chiều phụ thuộc

| Thành phần | Trách nhiệm | Phụ thuộc vào |
| --- | --- | --- |
| `pipeline/source.py` | Đọc frame từ camera/video cục bộ và timestamp nguồn | OpenCV |
| `detection/face.py` | Trích xuất landmark khuôn mặt, vùng cắt mắt và quan sát hình học | Adapter MediaPipe, geometry/types |
| `features/geometry.py` | Hình học landmark thuần túy như EAR và MAR | NumPy |
| `models/ear.py`, `models/eye_cnn.py` | Ước lượng trạng thái mắt từ hình học landmark hoặc vùng cắt CNN | Types; luồng CNN dùng thêm PyTorch tùy chọn |
| `features/temporal.py`, `features/extra.py` | Theo dõi nhắm mắt theo thời gian, PERCLOS, ngáp và tư thế đầu | Types, geometry và cấu hình |
| `pipeline/decision.py` | Chuyển đổi bằng chứng theo thời gian thành trạng thái và lý do | Bản ghi đặc trưng và cấu hình |
| `pipeline/alerts.py`, `utils/overlay.py` | Tác dụng phụ phát âm thanh và hiển thị overlay | Bản ghi quyết định và quan sát |
| `utils/config.py`, `utils/files.py` | Kiểm tra cấu hình và hàm dùng chung ghi JSON / tính SHA-256 | PyYAML, stdlib |
| `pipeline/realtime.py` | Kết nối đầu vào, thị giác, đặc trưng, quyết định và hiển thị | Các module phía trên |
| `experiments/` | Chạy các phương pháp trên dữ liệu chỉ định, replay sweep và xuất bảng (`export.py`) | Module detection/feature/decision tái sử dụng; không phụ thuộc UI/âm thanh |
| `scripts/` | Cung cấp lệnh wrapper mỏng cho chuẩn bị dữ liệu/train/export | Gói `drowsyalert` đã cài |

Các module thuật toán không được tự mở camera, vẽ overlay hay phát âm thanh. Tầng hiển thị và tầng chạy thí nghiệm cùng dùng chung kiểu dữ liệu đầu ra có định kiểu để toàn bộ logic quyết định kiểm thử được mà không cần webcam.

## Luồng dữ liệu khi chạy

```text
camera/video
  -> frame có timestamp
  -> quan sát khuôn mặt và landmark
  -> vùng cắt mắt + hình học EAR
       ├── ước lượng mắt bằng landmark -> luồng nghiên cứu PERCLOS chính
       └── ước lượng mắt bằng CNN      -> luồng phân loại tách biệt nguồn
  -> đặc trưng thời gian + tín hiệu ngáp / tư thế đầu tùy chọn
  -> phương pháp quyết định (A/B/C)
       ├── demo trực tiếp: trạng thái, overlay và âm thanh tùy chọn
       └── thí nghiệm: bản ghi từng frame/sự kiện và metric
```

Mất khuôn mặt, vùng cắt lỗi, landmark không hợp lệ, dự đoán không chắc chắn hoặc khoảng trống timestamp vượt ngưỡng đều là bằng chứng không xác định (`UNKNOWN`), không bao giờ tự động quy thành mắt mở. Timestamp webcam trực tiếp dùng đồng hồ đơn điệu (`monotonic`); timestamp video ghi sẵn dùng media time gốc. Nguồn đầu vào và hệ thời gian đều được ghi vào kết quả đầu ra.

## Dữ liệu và artifact sinh tự động

- `data/` lưu dữ liệu nguồn/đã xử lý/tình nguyện viên ở cục bộ. Video thô hoặc dữ liệu cá nhân tuyệt đối không được commit.
- `models/pretrained/` lưu tài nguyên suy luận tải về; `models/checkpoints/` lưu checkpoint đã train cục bộ. Xuất xứ và cấu hình đi kèm được ghi trong metadata hoặc tài liệu.
- `outputs/results/`, `outputs/figures/` và `outputs/logs/` chứa artifact sinh tự động và mặc định nằm ngoài kiểm soát phiên bản.
- `src/drowsyalert/assets/` chứa tài nguyên cần lúc chạy và được đóng gói cùng ứng dụng.
- `tests/` chứa bộ kiểm thử tự động.

Các file `.gitignore` giữ lại cấu trúc thư mục rỗng và hướng dẫn README trong khi loại trừ dữ liệu cục bộ, trọng số model, môi trường ảo, cache và đầu ra sinh tự động.

## Quy tắc bảo trì

- Giữ ổn định tên gói `drowsyalert` và entry point CLI.
- Đặt thuật toán tái sử dụng trong `src/drowsyalert/`; giữ wrapper lệnh trong `scripts/` và phần nối demo/UI trong `demo/` hoặc điểm kết hợp của pipeline.
- Đặt mã thí nghiệm trong `src/drowsyalert/experiments/`; không đặt mã thực thi vào `outputs/`.
- Giữ nhóm phụ thuộc cân đối: OpenCV/MediaPipe cho runtime, PyTorch tùy chọn cho `cnn`, và thư viện huấn luyện/đánh giá ở nhóm `train`.
- Cập nhật tài liệu này khi trách nhiệm thư mục hoặc hợp đồng luồng dữ liệu thay đổi.
