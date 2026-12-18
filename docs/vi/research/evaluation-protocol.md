# Protocol đánh giá theo thời gian DrowsyAlert

**Mã Protocol:** `drowsyalert-video-eval-v1.2` (sửa đổi bổ sung từ `drowsyalert-video-eval-v1.1`)
**Ngày lập:** 2026-10-26 (bổ sung v1.2 ngày 2026-12-18)
**Trạng thái:** ĐÃ ĐƯỢC CHỦ DỰ ÁN PHÊ DUYỆT VÀ ĐÓNG BĂNG (`v1.1` ngày 2026-10-26; sửa đổi `v1.2` ngày 2026-12-18)
**Bổ sung v1.1:** Chủ dự án phê duyệt phương án đánh giá NITYMED `clip-disjoint` có công bố giới hạn vì gói tải về từ nhà cung cấp không có ánh xạ người tham gia tới clip. Bản sửa đổi này không tuyên bố tổng quát hóa độc lập theo người.
**Bổ sung v1.2:** Ngày 2026-12-18, chủ dự án phê duyệt phương án chú thích 26 clip `test` held-out bằng đánh giá trực quan AI mù hoàn toàn (`annotation_source="ai_visual_blind_review"`, `annotator_id="ai-visual-blind-reviewer"`, `adjudication="not_applicable"`, `confidence="not_provided"`) chỉ từ ảnh ghép khung hình có timestamp, tuyệt đối không tiếp cận dự đoán DrowsyAlert, EAR, MAR, tư thế đầu hay PERCLOS. Phương pháp này **không** phải đánh giá độc lập bởi con người hay đối soát nhiều người review. 12 clip `validation` vẫn giữ nguyên chú thích của con người (`annotation_source="independent_human_review"`, `adjudication="single_reviewer"`).

Tài liệu này cố định các định nghĩa được duyệt theo `T-126`. Các trường dữ liệu phụ thuộc vào chú thích hoàn chỉnh và kiểm định cuối vẫn là cổng bằng chứng `T-139`; việc chúng chưa hoàn tất chặn lần chạy kết luận cuối nhưng không mở lại các quy tắc chấm điểm dưới đây.

## 1. So sánh nghiên cứu

So sánh chính chạy lại cùng các dòng thời gian video khuôn mặt RGB đủ điều kiện với:

- **A**: PERCLOS suy từ landmark và quy tắc nhắm mắt kéo dài dùng chung;
- **B**: A cộng bằng chứng ngáp (`yawn`) hợp lệ trong vùng PERCLOS kết hợp đã cấu hình;
- **C**: A cộng bằng chứng cúi đầu tương đối hợp lệ trong cùng vùng PERCLOS kết hợp.

Cả ba phương pháp dùng chung nguồn mắt `landmark_ear`, media timestamp, quy tắc hợp lệ khuôn mặt, chính sách một mắt, cửa sổ thời gian, quy tắc gap/coverage, ngưỡng PERCLOS chính và kết hợp, quy tắc nhắm mắt kéo dài, danh sách clip, nhãn chuẩn và bộ khớp sự kiện. Chỉ khác nhau ở tín hiệu phụ đặt tên và các tham số phụ khai báo riêng. Nếu sau này đánh giá PERCLOS từ CNN, kết quả đó là nhánh phụ được gắn nhãn tách biệt.

## 2. Dataset và phân chia tập

- Nguồn / phiên bản chọn: **Tồn kho cục bộ NITYMED HDTV720, trang nguồn cập nhật gần nhất 2022-05-25; luồng dữ liệu công khai được duyệt**
- Giấy phép và ngày thu nhận: **Nhà cung cấp công bố CC BY; thu nhận ngày 2026-10-26 qua cổng truy cập theo nhóm; chủ dự án giữ bằng chứng truy cập ngoài Git**
- SHA-256 dataset / gói nén: **Không giữ file nén gốc. Hash từng video được lưu trong manifest cục bộ `bb654b8c5f7104d23268503f02935d3c30974a0199fa4c64d3b8fe4985816307`**
- Nguồn / phiên bản chú thích: **12 clip `validation`: `independent_human_review` (`single_reviewer`, [annotation-review.md](../guides/annotation-review.md)); 26 clip `test` theo bổ sung v1.2: `ai_visual_blind_review` (`adjudication="not_applicable"`, chỉ xem ảnh ghép khung hình có timestamp, mù hoàn toàn với đầu ra detector — không phải review độc lập của con người)**
- Định danh người / phiên: **Không có trong bố cục dữ liệu tải về; giới hạn được công bố và không suy đoán danh tính từ ngoại hình hay tên file**
- Định danh manifest split validation/test: **`2e4e0ea7eb2e529ea2db2f692444768a4de91023d9ce29829bcbdab911cbd047`; danh sách đã kiểm toán tại [evaluation-split-v1.1.md](evaluation-split-v1.1.md)**

Tập v1.1 sử dụng toàn bộ `19` clip `microsleep` hiện có và `19` clip `yawning` chọn theo seed cố định, cân bằng và tách biệt theo clip (`clip-disjoint`):

- validation: `6` clip microsleep + `6` clip yawning;
- held-out test: `13` clip microsleep + `13` clip yawning;
- 4 clip đã xem trong pilot bị khóa vào validation;
- seed chọn lọc: `42`; thành viên và hash được lưu trước khi tiếp tục chú thích.

Không clip, frame dẫn xuất hay hash nội dung nào được xuất hiện ở cả validation và test. Vì thiếu mã người tham gia nên không thể chứng minh tách người; mọi kết quả phải ghi `"clip-disjoint"` và công bố nguy cơ trùng người. Nếu sau này có ánh xạ chính thức từ nhà cung cấp, mọi thay đổi chia tập phải mở phiên bản protocol mới và tuyệt đối không sắp xếp lại test sau khi đã xem nhãn hoặc kết quả test.

Dữ liệu validation được dùng để chọn ngưỡng EAR/PERCLOS/ngáp/tư thế đầu, thời lượng, quy trình gốc tham chiếu và dung sai. Sau khi chọn xong, cấu hình phân giải và hash manifest phải được đóng băng. Tập test held-out chỉ được đánh giá đúng một lần không thay đổi ngưỡng.

## 3. Chú thích tham chiếu

Chú thích dùng đơn vị giây theo media time của video với schema tối thiểu:

| Trường | Quy tắc |
|---|---|
| `clip_id` | ID ổn định không định danh ánh xạ riêng tư tới hash nội dung nguồn |
| `subject_group` / `session_group` | Bắt buộc để tách chống rò rỉ khi có sẵn thông tin người/phiên |
| `start_seconds`, `end_seconds` | Hữu hạn, `0 <= start < end <= thời lượng media` |
| `label` | `drowsy_event` hoặc nhãn hành vi quan sát được như `microsleep`, `prolonged_eye_closure`, `yawn`, `head_nod` |
| `annotation_source` | Nhãn gốc của nhà cung cấp hoặc chú thích độc lập của con người; không bao giờ từ dự đoán DrowsyAlert |
| `annotator_id`, `adjudication` | Mã người review ẩn danh và trạng thái đối soát khi gán nhãn thủ công |
| `confidence` | Thang đo khai báo hoặc `not_provided`; không suy đoán ngầm |
| Nhãn điều kiện | `glasses`, `lighting`, `head_movement` chỉ điền khi quan sát thấy rõ hoặc nguồn cung cấp; ngược lại ghi `unknown` |

Mẫu CSV chỉ có header được theo dõi tại [annotation-template.csv](../../en/research/annotation-template.csv) (giải thích tiếng Việt tại [annotation-template.md](annotation-template.md)). Trình nạp trong `drowsyalert.experiments.annotations` bắt buộc đúng thứ tự cột, thời gian hữu hạn trong biên clip, định danh ổn định, giá trị enum hợp lệ, đối soát hoàn chỉnh và không rò rỉ split; từ chối dòng trùng hoặc nguồn nhãn vòng lặp theo detector và không bao giờ lưu pixel video.

Các giá trị kiểm soát được duyệt:

- `split`: `validation` hoặc `test`;
- `label`: `drowsy_event`, `microsleep`, `prolonged_eye_closure`, `yawn`, hoặc `head_nod`;
- `adjudication`: `provider`, `agreed`, `resolved`, `single_reviewer`, hoặc `not_applicable` (`pending` chỉ nạp được cho bản nháp và bị từ chối ở đánh giá chính thức);
- `glasses` / `head_movement`: `present`, `absent`, hoặc `unknown`;
- `lighting`: `normal`, `low`, hoặc `unknown`.

Đích chính (`primary endpoint`) là các sự kiện `microsleep` được review độc lập: điểm đầu là frame đầu tiên cho thấy chuyển sang cơn ngủ gật/mất tỉnh táo ngắn rõ rệt; điểm cuối là frame đầu tiên cho thấy mắt/mặt tỉnh táo trở lại. Nếu không phân biệt chắc chắn được biên, khoảng đó giữ `pending`/mơ hồ và bị loại kèm lý do trước khi đóng băng. Tên thư mục của nhà cung cấp không tự động tạo mốc bắt đầu/kết thúc.

`yawn` là đích hành vi quan sát thứ cấp, không được gộp ngầm vào kết quả `microsleep` / System Accuracy chính. Các giá trị đầu ra của thuật toán (EAR, PERCLOS, MAR, pose hoặc cảnh báo DrowsyAlert) không bao giờ được dùng làm mốc tham chiếu vì sẽ tạo lỗi vòng tròn.

Nếu có hai người review độc lập, họ chấm độc lập không xem dự đoán và đối soát bất đồng trước khi mở tập test; nếu chỉ có một người review đủ năng lực, phải ghi `single_reviewer` và công bố hạn chế này thay vì ngụ ý có đối soát độc lập.

## 4. Đợt cảnh báo dự đoán

Một đợt cảnh báo dự đoán bắt đầu khi chuyển sang `ALERT` và kết thúc ở trạng thái khác `ALERT` đầu tiên sau đó hoặc hết phần media hợp lệ. Các frame `ALERT` liên tiếp tính là một đợt; cooldown âm thanh không tạo thêm đợt phát hiện mới. `UNKNOWN` kết thúc một đợt cảnh báo và cộng vào thời lượng mất quan sát. Trạng thái bám theo media time chứ không phải thời gian đồng hồ thực thi.

## 5. Quy tắc khớp một-một đã đóng băng

Duyệt các sự kiện tham chiếu theo thứ tự thời gian. Ghép mỗi sự kiện với thời điểm khởi phát cảnh báo chưa ghép sớm nhất nằm trong khoảng:

`[bắt đầu tham chiếu - dung sai sớm, kết thúc tham chiếu + dung sai trễ]`

Dung sai cố định được phê duyệt là **1.0 giây sớm** và **2.0 giây trễ**. Mỗi cảnh báo và mỗi sự kiện tham chiếu chỉ được khớp tối đa một lần. Sự kiện tham chiếu không khớp là `FN`; cảnh báo không khớp là `FP`. Thay đổi dung sai tạo ra phiên bản protocol mới và làm mất hiệu lực so sánh test trước đó.

Độ trễ là `khởi phát cảnh báo khớp - bắt đầu tham chiếu` theo giây media. Độ trễ âm được giữ nguyên để ghi nhận phát hiện sớm, không cắt về `0`. Một cảnh báo liên tục bắt đầu từ trước cửa sổ khớp là báo động giả và không thể dùng lại cho sự kiện đến sau. Sự kiện bỏ sót không có độ trễ số và bị loại khỏi thống kê độ trễ trong khi vẫn tính vào số lượng bỏ sót (`FN`).

## 6. Metric và mẫu số

Báo cáo cho từng phương pháp trên cùng tập clip đủ điều kiện:

- `TP`, `FP`, `FN`, `Precision`, `Recall`, `F1` cấp sự kiện;
- số lần bỏ sót (`miss`) và số đợt báo giả (`false_alarm_episodes`);
- số báo động giả mỗi **giờ quan sát hợp lệ** làm tỷ lệ chính, kèm tổng giờ clip và thời lượng `valid`/`unknown` để độ phủ thấp không làm đẹp kết quả giả tạo;
- danh sách độ trễ từng lần khớp kèm số lượng, trung vị, trung bình, độ lệch chuẩn, min, max và phân vị `25th`/`75th` (không chèn `0` cho ca bỏ sót);
- số giây `valid`, `unknown` và độ phủ quan sát (`coverage`);
- thống kê số clip, người tham gia, phiên, sự kiện và điều kiện đủ điều kiện;
- thông lượng xử lý/thời gian chạy máy tách biệt với độ trễ cảnh báo theo media time.

Phép chia cho 0 trả về `null`/không khả dụng kèm mẫu số thực chứ không bịa `0`. Accuracy phân loại ảnh mắt Phase 3 tách biệt hoàn toàn với các metric sự kiện video.

## 7. Định nghĩa System Accuracy đã đóng băng

Sử dụng các ô media time liên tiếp nửa mở có **độ rộng `1.0` giây và bước nhảy `1.0` giây** (các ô không chồng lấn; ô cuối cùng ở cuối clip có thể ngắn hơn). Ngưỡng chiếm dụng trong ô **`0.50`** gắn nhãn tham chiếu dương tính khi sự kiện buồn ngủ chính phủ ít nhất một nửa thời lượng hợp lệ của ô, ngược lại là âm tính (`0.50` không phải bước nhảy hay mức chồng lấn). Ô dự đoán là dương tính khi `ALERT` phủ tối thiểu `0.50` và âm tính khi `NORMAL` phủ tối thiểu `0.50`; nếu hòa hoặc không bên nào đạt `0.50`, ô đó mang nhãn `UNKNOWN`.

Primary System Accuracy là `(đúng dương + đúng âm) / tổng số ô có nhãn đủ điều kiện`; ô `UNKNOWN` nằm nguyên trong mẫu số và không bao giờ tính là bình thường đúng. Đồng thời báo cáo Observed-only Accuracy kèm độ phủ để chẩn đoán. Mục tiêu `>= 0.90` của đề tài chỉ được đánh giá trên video sau khi hoàn tất chạy held-out theo đúng định nghĩa này.

## 8. Điều kiện, loại trừ và lỗi quan sát

Chỉ phân tầng theo kính, ánh sáng yếu và chuyển động đầu khi nguồn hoặc người chú thích cung cấp nhãn đó và phải ghi số lượng từng nhóm con; không suy điều kiện từ lỗi mô hình. Ghi nhận tách biệt không mặt, nhiều mặt, lỗi landmark/vùng cắt, CNN bất định, khoảng trống dài, lỗi media và lỗi xử lý. Chỉ được loại trừ clip theo quy tắc khai báo trước kèm `clip_id`, lý do và giai đoạn; tuyệt đối không loại clip vì một phương pháp chạy kém.

Cả A, B, C đều dùng chung mặt nạ hợp lệ khi so sánh. Việc thiếu tín hiệu phụ riêng của một phương pháp vẫn tính vào bằng chứng của phương pháp đó chứ không được bỏ mẫu đó ra khỏi mẫu số riêng lẻ.

## 9. Quyền riêng tư và rà soát

Video công khai/hạn chế thô, định danh người tham gia, chú thích gắn danh tính và artifact chạy sinh tự động đều nằm ngoài Git. Chỉ công bố phần được thỏa thuận nguồn cho phép. Thu hình tình nguyện viên bị chặn cho tới khi có phê duyệt đạo đức và quy trình đồng thuận/lưu trữ/xóa bằng văn bản. DrowsyAlert vẫn là prototype nghiên cứu, không phải hệ thống an toàn hay y tế.

## 10. Hồ sơ phê duyệt

| Hạng mục quyết định | Giá trị / trạng thái đóng băng | Người duyệt / ngày |
|---|---|---|
| Nguồn dataset & quyền dùng | NITYMED HDTV720 qua cổng chính thức theo CC BY; giữ bằng chứng ngoài Git | Chủ dự án, 2026-10-26 |
| Quy ước nhãn sự kiện chính | Validation: `single_reviewer` của con người cho `microsleep`; Held-out test (v1.2): `ai_visual_blind_review` (`not_applicable`, mù với đầu ra detector); `yawn` là đích thứ cấp tách riêng | Chủ dự án, 2026-10-26; sửa đổi v1.2 2026-12-18 |
| Chia tập dữ liệu | Split cân bằng 38 clip: validation `6+6`, test `13+13`; khóa clip pilot vào validation; công bố nguy cơ trùng người | Chủ dự án, sửa đổi v1.1 2026-10-26 |
| Quy tắc khớp sự kiện | Cảnh báo chưa ghép sớm nhất trong cửa sổ `-1.0 / +2.0` giây (tính cả biên) | Chủ dự án, 2026-10-26 |
| Mẫu số báo động giả | Giờ quan sát hợp lệ; báo cáo kèm thời lượng eligible và unknown | Chủ dự án, 2026-10-26 |
| Độ trễ và bỏ sót | Độ trễ media time có dấu; bỏ sót loại khỏi độ trễ và tính là `FN` | Chủ dự án, 2026-10-26 |
| System Accuracy | Ô 1 giây không chồng lấn bước nhảy 1 giây; ngưỡng chiếm dụng `0.50` cho cả tham chiếu và dự đoán; `UNKNOWN` tính sai ở mẫu số chính | Chủ dự án, 2026-10-26 |
| Chọn và đóng băng ngưỡng | Chỉ dùng validation; test held-out chạy đúng một chiều | Chủ dự án, 2026-10-26 |
| Hướng dữ liệu tình nguyện viên | Chưa cho phép thu thập; chỉ dùng dữ liệu công khai | Chủ dự án, 2026-10-26 |

Phê duyệt này đóng băng các định nghĩa đánh giá và công bố chú thích AI mù `v1.2` cho tập test held-out. Kết quả cuối trên NITYMED chỉ hỗ trợ kết luận so sánh `clip-disjoint` với chú thích AI mù trên tập test, không tuyên bố đối soát độc lập của con người hay tổng quát hóa độc lập theo người.
