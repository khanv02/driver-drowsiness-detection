# Đánh giá pilot 4 clip NITYMED

**Ngày:** 2026-10-26
**Trạng thái:** Chỉ là pilot kiểm tra tích hợp — không phải bằng chứng nghiên cứu trên held-out

Pilot này xác minh chuỗi quy trình gồm chú thích media time đã review, replay A/B/C headless, xuất hồ sơ chạy, khớp sự kiện, tính độ trễ, độ phủ, System Accuracy, tóm tắt lỗi quan sát và xuất bảng so sánh hoạt động ăn khớp với nhau. Không được trích dẫn số liệu này làm kết quả so sánh cuối cùng của Phase 6.

## Định danh artifact đã đóng băng cho pilot

- Dataset: `nitymed-hdtv720`
- Video manifest SHA-256: `bb654b8c5f7104d23268503f02935d3c30974a0199fa4c64d3b8fe4985816307`
- Pilot annotation SHA-256: `7ebd51ac7af75ed39534261eed113ba25dd7ac1949a17142b8735f362a65d934`
- Batch-plan SHA-256: `10db2c31de4c110a03bc4b39714284d63421573fc1176577c1207b52b2043d3b`
- Mã split: `nitymed-pilot-4-v1` (`validation`, chỉ dùng cho pilot)
- Nguồn mắt: `landmark_ear`
- Các phương pháp: A `PERCLOS`, B `PERCLOS + yawn`, C `PERCLOS + head pose`
- Thư mục đầu ra (bị Git bỏ qua): `outputs/results/nitymed-pilot-v1/`

Tập pilot gồm 4 clip (2 clip thuộc nhóm microsleep và 2 clip nhóm yawning), tổng `310,72` giây media hợp lệ, `3` sự kiện microsleep chính được review và `6` sự kiện ngáp thứ cấp. Một người review thuộc chủ dự án cung cấp các khoảng thời gian; các lần bấm trùng chồng lấn được gộp, đánh dấu microsleep ngắn hơn 2 giây theo hướng dẫn pilot và yawn ngắn hơn 1 giây đã được loại bỏ. Bản nháp gốc được lưu cục bộ trong vùng dữ liệu bị Git bỏ qua.

## Kết quả pilot

Toàn bộ `12` lượt replay theo kế hoạch đều hoàn tất không lỗi. Dưới cấu hình tạm thời này, A, B và C cho các đợt cảnh báo giống hệt nhau:

| Thước đo | A | B | C |
|---|---:|---:|---:|
| Số sự kiện microsleep tham chiếu | 3 | 3 | 3 |
| Số đợt cảnh báo | 9 | 9 | 9 |
| TP / FP / FN | 2 / 7 / 1 | 2 / 7 / 1 | 2 / 7 / 1 |
| Event Precision | 0.2222 | 0.2222 | 0.2222 |
| Event Recall | 0.6667 | 0.6667 | 0.6667 |
| Event F1 | 0.3333 | 0.3333 | 0.3333 |
| Báo động giả mỗi giờ hợp lệ | 132.8273 | 132.8273 | 132.8273 |
| Primary System Accuracy (ô 1s) | 0.1981 | 0.1981 | 0.1981 |
| Observed-only Accuracy | 0.3229 | 0.3229 | 0.3229 |
| Độ phủ quan sát | 0.6106 | 0.6106 | 0.6106 |
| Số sự kiện phát hiện / bỏ sót | 2 / 1 | 2 / 1 | 2 / 1 |
| Độ trễ trung bình có dấu (chỉ ca khớp) | 5.18 s | 5.18 s | 5.18 s |
| Thời gian xử lý trung bình / frame | 15.32 ms | 15.57 ms | 16.17 ms |

Hai độ trễ khớp ghi nhận là `6,80 s` và `3,56 s`. Thời lượng `UNKNOWN` chiếm `121,00 s` trên `310,72 s`, chủ yếu do khởi động cửa sổ thời gian `30 s` (`113,92 s` gộp qua 4 clip); mất mặt chiếm `7,04 s` và lỗi vùng mắt chiếm `0,04 s`.

## Diễn giải và giới hạn

- Kết quả A/B/C giống nhau nghĩa là các nhánh tín hiệu phụ chưa làm thay đổi đợt cảnh báo trên pilot nhỏ với ngưỡng tạm thời, không chứng minh các tín hiệu phụ vô ích hay tương đương nhau.
- Độ chính xác, Precision và tỷ lệ báo động giả còn kém và được báo cáo thẳng; điều này cho thấy mặc định demo chưa phải ngưỡng thí nghiệm phù hợp.
- Chưa có mã người tham gia nên chưa chứng minh tách độc lập theo người.
- `4` clip validation và `3` sự kiện chính là quá nhỏ để rút ra kết luận tổng quát.
- Nhãn do một người gán và đã qua chuẩn hóa chồng lấn/thời lượng có công bố.
- Các điều kiện kính, chuyển động đầu và ánh sáng từng sự kiện giữ là `unknown` nên chưa thể phân tầng theo điều kiện.
- Cửa sổ `60 s` tạo ra phần lớn thời lượng chưa sẵn sàng trên các clip ngáp ngắn.
- Góc tham chiếu cố định `0.0` độ ở phương pháp C chỉ dùng để kiểm tra thông luồng đầu cuối, không phải bằng chứng được validation chọn cho so sánh cuối.

Pilot hoàn thành mục tiêu tích hợp phần mềm của `T-145`. `T-139` và nghiên cứu A/B/C cuối vẫn chờ chú thích độc lập đầy đủ và phân chia hợp lệ; không có ngưỡng test nào được chọn từ pilot này.
