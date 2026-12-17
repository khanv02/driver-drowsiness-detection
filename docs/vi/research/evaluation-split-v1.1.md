# Split đánh giá NITYMED v1.1

**Protocol:** `drowsyalert-video-eval-v1.1`
**Seed chọn lọc:** `42`
**Kiểu tách tập:** Tách độc lập theo clip (`clip-disjoint`); không có ánh xạ người tham gia
**Định danh split chuẩn:** `2e4e0ea7eb2e529ea2db2f692444768a4de91023d9ce29829bcbdab911cbd047`

Artifact cục bộ (bị Git bỏ qua):

| Artifact | SHA-256 của tệp |
|---|---|
| `evaluation-split-v1.1.csv` | `13f0133e0b729a1b45fb480dab32cccea64aabe37154f130005e5ed15ddcf65e` |
| `evaluation-worklist-v1.1.csv` | `5ca1246e5361ec4075acc86d4253c7e2a346f4fb7ce3aa0ff4d3ac4b2a5ff67b` |
| `review-schedule-v1.1.csv` | `1a24bfb7d71aca9d4802372725ccf46be7344c86136be71a7b005f66429fc3a9` |

Tập dữ liệu dùng toàn bộ `19` clip microsleep hiện có và `19` clip yawning chọn tất định. Không có `clip_id` hay hash nội dung nào trùng giữa hai phân vùng. Bốn clip đã xem ở pilot được khóa cố định vào validation. Thành viên cụ thể đã được đóng băng trước khi tiếp tục chú thích hay chấm điểm held-out.

## Thống kê số lượng

| Phân vùng / phân loại | Nữ | Nam | Tổng |
|---|---:|---:|---:|
| Validation microsleep | 3 | 3 | 6 |
| Validation yawning | 3 | 3 | 6 |
| Test microsleep | 5 | 8 | 13 |
| Test yawning | 7 | 6 | 13 |

- Thời lượng validation: `939,72` giây trên `12` clip.
- Thời lượng test: `2.011,64` giây trên `26` clip.
- Tổng thời lượng đã chọn: `2.951,36` giây (khoảng `49 phút 11 giây`).
- Toàn bộ `12` clip validation đã được review. `26` clip test held-out được chia vào `7` đợt review còn chờ.

## Danh sách clip Validation (`12`)

- `P1042751_720`, `P1042760_720`, `P1042762_720`, `P1042776_720`
- `P1042797_720`, `P1043081_720`, `P1043084_720`, `P1043089_720`
- `P1043090_720`, `P1043106_720`, `P1043112_720`, `P1043115_720`

## Danh sách clip Test held-out (`26`)

- `P1042748_720`, `P1042756_720`, `P1042757_720`, `P1042764_720`
- `P1042767_720`, `P1042769_720`, `P1042772_720`, `P1042786_720`
- `P1042787_720`, `P1042793_720`, `P1042795_720`, `P1042796_720`
- `P1042799_720`, `P1043067_720`, `P1043068_720`, `P1043075_720`
- `P1043083_720`, `P1043085_720`, `P1043094_720`, `P1043100_720`
- `P1043101_720`, `P1043114_720`, `P1043119_720`, `P1043122_720`
- `P1043129_720`, `P1043134_720`

Các clip test có thể được chú thích độc lập khi người review hoàn toàn không xem đầu ra mô hình, nhưng nhãn và kết quả test tuyệt đối không được dùng để chọn ngưỡng. Replay tập test chỉ diễn ra đúng một lần sau khi cấu hình validation được đóng băng.

## Hạn chế cần công bố

NITYMED mô tả có `21` người tham gia, nhưng cấu trúc tệp tải về không ánh xạ clip tới từng người. Phân tầng theo thư mục giới tính giúp giảm mất cân bằng quan sát được nhưng không ngăn được khả năng cùng một người xuất hiện ở cả hai phân vùng. Mọi kết luận công bố bắt buộc phải ghi rõ `clip-disjoint` và công bố nguy cơ trùng người tham gia, không tuyên bố tổng quát hóa độc lập theo người.
