# Thẻ Dataset NITYMED HDTV720

**Mã dataset cục bộ:** `nitymed-hdtv720`
**Ngày kiểm kê:** 2026-10-26
**SHA-256 manifest kiểm kê:** `bb654b8c5f7104d23268503f02935d3c30974a0199fa4c64d3b8fe4985816307`
**Mức sẵn sàng đánh giá:** Đã thu nhận và kiểm chứng giải mã; Protocol v1.1 và split `clip-disjoint` 38 clip đã được duyệt. Kiểm định chú thích/manifest test cuối vẫn còn mở ở `T-139`. Không có ánh xạ người tham gia tới clip, nên phải công bố nguy cơ trùng người và không tuyên bố tổng quát hóa độc lập theo người.

## Nguồn gốc và phạm vi sử dụng

- Nhà cung cấp: Cổng dữ liệu NITYMED, Đại học Peloponnese (<https://datasets.esdalab.ece.uop.gr/>).
- Ngày cập nhật trang nguồn: 2022-05-25.
- Giấy phép nhà cung cấp công bố: Creative Commons Attribution (CC BY), kèm yêu cầu trích dẫn một hoặc các bài báo công bố dataset.
- Đường thu nhận: biểu mẫu truy cập chính thức của nhà cung cấp và các gói tải HDTV720 theo nhóm. Chủ dự án lưu giữ bằng chứng xác nhận truy cập ngoài Git.
- Phạm vi cục bộ: chỉ lưu các file MP4 HDTV720 đã giải nén; không giữ file nén gốc nên không có hash file nén, bù lại manifest cục bộ lưu SHA-256 cho từng video.
- Video thô và manifest sinh ra nằm trong thư mục `data/` được Git bỏ qua, không phân phối lại.

Các thư mục phân loại chỉ phản ánh cách nhóm clip của nhà cung cấp, không chứa mốc bắt đầu/kết thúc sự kiện và không được dùng làm nhãn thời gian chuẩn. Protocol v1.1 khóa một split cân bằng 38 clip (`12` validation và `26` held-out test); 4 clip đã xem trong pilot được khóa vào validation.

## Thống kê kiểm kê thực tế

| Nhóm | Số video |
|---|---:|
| Yawning / Male | 48 |
| Yawning / Female | 59 |
| Microsleep / Male | 11 |
| Microsleep / Female | 8 |
| **Tổng cộng** | **126** |

- Tổng dung lượng: `697.049.508` byte (`664,76 MiB`).
- Tổng thời lượng media: `5.860,677` giây (khoảng `97 phút 41 giây`).
- Kiểm tra giải mã: cả `126` video đều mở được và trả về frame đầu tiên.
- Độ phân giải: tất cả `126` video đều là `1280x720`.
- Tốc độ khung hình: `125` video báo `25 FPS`; riêng `P1042749_720.mp4` báo `24 FPS`, nên trình đánh giá phải dùng media timestamp thực của từng video thay vì giả định cố định `25 FPS`.
- Hash nội dung trùng lặp: không có.
- Clip ID trùng lặp: không có.

Trang cung cấp vừa ghi "130 video" vừa liệt kê tổng các nhóm là `107` yawning + `21` microsleep (`128`), trong khi gói HDTV720 tải về thực tế chứa `107` yawning + `19` microsleep (`126`). Sai lệch này được công bố thẳng thay vì tự ý chỉnh sửa; manifest cục bộ định nghĩa chính xác tập dữ liệu dự án sử dụng.

## Artifact cục bộ

- Thư mục video thô: `data/raw/nitymed/DSM_Dataset-HDTV720/`
- Manifest sinh ra: `data/processed/nitymed/video-manifest.csv`
- Lệnh tạo manifest: `scripts/prepare_video_manifest.py`

Cả hai đường dẫn dữ liệu đều bị Git bỏ qua. Tạo lại manifest từ thư mục gốc bằng lệnh:

```powershell
uv run python scripts/prepare_video_manifest.py `
  --root data/raw/nitymed/DSM_Dataset-HDTV720 `
  --output data/processed/nitymed/video-manifest.csv `
  --retrieval-date 2026-10-26
```

Lệnh sẽ từ chối ghi đè manifest đang tồn tại trừ khi truyền `--overwrite`.

## Hạn chế nghiên cứu và cổng tiếp theo

- Gói tải không có ánh xạ xác minh giữa người tham gia và clip. Không được đoán mã người từ tên file, ngoại hình hay thư mục giới tính, và chưa chứng minh được chia tập tách người (`subject-disjoint`).
- Gói tải không có sẵn nhãn thời điểm bắt đầu/kết thúc theo media time; người review phải chú thích độc lập với dự đoán của DrowsyAlert.
- Nhãn kính, ánh sáng và chuyển động đầu không được cung cấp theo từng sự kiện và giữ là `unknown` trừ khi được review độc lập.
- Toàn bộ `126` clip thô khởi tạo ở `split=unassigned`; Protocol v1.1 khóa một tập con cân bằng 38 clip (`12` validation đã review và `26` test held-out đang chờ). Chấm điểm held-out vẫn bị cấm cho tới khi đóng băng validation (`T-158`), hoàn tất review mù tập test (`T-159`) và kiểm định manifest (`T-139`).
