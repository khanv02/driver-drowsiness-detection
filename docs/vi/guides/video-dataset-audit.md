# Kiểm toán dataset video theo thời gian (Phase 6)

**Ngày kiểm toán:** 2026-10-26
**Trạng thái hiện tại:** Đã thu nhận và kiểm toán toàn vẹn bộ NITYMED HDTV720. Protocol v1.1 và split cân bằng 38 clip (`12` clip validation đã review, `26` clip test held-out đang chờ) đã được đóng băng theo `T-126`; review mù 26 clip test (`T-159`) và kiểm tra manifest cuối (`T-139`) vẫn đang mở trước khi chạy đánh giá held-out.

Phase 6 cần video khuôn mặt kèm bằng chứng sự kiện định vị theo thời gian. Bộ ảnh mắt tĩnh CEW dùng ở Phase 3 không thể cung cấp thời điểm bắt đầu/kết thúc sự kiện, độ trễ cảnh báo, tỷ lệ báo động giả theo thời gian hay so sánh A/B/C trên video có kiểm soát.

## Tồn kho cục bộ hiện tại

- Toàn bộ gói NITYMED HDTV720 chính thức hiện nằm trong thư mục `data/` bị Git bỏ qua: `126` video MP4, `697.049.508` byte và `5.860,677` giây media.
- Tất cả video đều giải mã ở độ phân giải `1280x720`; `125` video có `25 FPS` và 1 video (`P1042749_720.mp4`) có `24 FPS`.
- Manifest cục bộ và các sai lệch cụ thể được ghi tại [Thẻ dataset NITYMED](../research/nitymed-dataset-card.md).
- Bản tải gốc không có sẵn nhãn thời gian và không có ánh xạ clip-tới-người tham gia đã xác minh, vì vậy mọi kết luận phải ghi rõ giới hạn này.
- Không cho phép thu thập video tình nguyện viên. Kiểm tra webcam bị hoãn là bằng chứng demo và không được dùng làm dữ liệu nghiên cứu held-out.
- Model MediaPipe và checkpoint EyeCNN trong thư mục ignored là thành phần thực thi, không phải nhãn tham chiếu.

## Đánh giá các bộ dữ liệu ứng viên

| Ứng viên | Bằng chứng nguồn gốc đã rà soát | Mức độ phù hợp theo thời gian | Quyền sử dụng & quyết định |
|---|---|---|---|
| NITYMED | Cổng dữ liệu Đại học Peloponnese mô tả 130 video MP4 lái xe ban đêm của 21 người, gồm nhóm yawning và microsleep, đa dạng người tham gia và hai độ phân giải | Clip tập trung vào sự kiện rất phù hợp, nhưng mô tả công khai chỉ nêu số lượng/phân loại chứ chưa có mốc onset/offset được kiểm chứng; vẫn cần chú thích thời gian độc lập | Cổng dữ liệu công bố Creative Commons Attribution (CC BY) và yêu cầu biểu mẫu truy cập ghi tên, đơn vị, email học thuật/doanh nghiệp. **Phương án thực tế được khuyến nghị**, phụ thuộc xác nhận truy cập của chủ dự án và phê duyệt của người hướng dẫn |
| NTHU-DDD | Thường được mô tả có cảnh lái xe bình thường, chớp mắt chậm, ngáp, gật đầu...; chưa xác minh được trang tải/điều khoản chính thức trong lần rà soát này | Có tiềm năng phủ hành vi tốt nhất nếu xác nhận được nhãn từng frame, mã người tham gia và điều khoản chính thức | **Chỉ ưu tiên nếu** chủ dự án xin trực tiếp từ đơn vị phát hành gốc và cung cấp tài liệu điều khoản/nhãn chính thức. Không dùng nguồn mirror chưa xác minh |
| UTA-RLDD | Trang UTA chính thức mô tả 180 video RGB (60 người, mỗi người 3 video ~10 phút), nhãn mức độ tỉnh táo/lơ mơ/buồn ngủ theo cả video và 5 fold theo người | Nhãn trạng thái chung cả video tự thân không cho biết thời điểm bắt đầu/kết thúc sự kiện nên không tính trực tiếp được độ trễ cảnh báo hay khớp sự kiện | Có link truy cập công khai nhưng trang đã xem không nêu rõ giấy phép tái sử dụng. Cần xác nhận điều khoản và chú thích thời gian lại từ đầu; **không phải lựa chọn ưu tiên số 1 cho Phase 6** |
| DROZY | ĐH Liège/ORBi cung cấp video NIR, timestamp, KSS, tín hiệu PVT/sinh lý, landmark và thỏa thuận chỉ dùng cho nghiên cứu/đánh giá | Nguồn gốc timestamp và người/phiên rất tốt, nhưng KSS là nhãn theo phiên chứ không phải mốc bắt đầu sự kiện khuôn mặt; ảnh NIR cũng khác miền RGB của demo hiện tại | Có thể tải từ ORBi. Thỏa thuận cấm phân phối lại, cấm thương mại, cấm tiết lộ danh tính và hiển thị ảnh không được phép công bố. Hữu ích cho phân tích buồn ngủ riêng nhưng **chưa đủ cho thước đo độ trễ sự kiện dự kiến** |
| Các bộ ảnh/crop trên Kaggle | Không xác minh được nguồn video gốc, phiên bản và quyền sử dụng hợp pháp | Nhãn ảnh tĩnh không thể chấm điểm sự kiện theo thời gian | Từ chối dùng cho Phase 6 trừ khi xác minh độc lập được video nguồn gốc, giấy phép, nhóm người/phiên và nhãn thời gian |

Các trang nguồn gốc đã kiểm tra:

- Cổng NITYMED: <https://datasets.esdalab.ece.uop.gr/>
- Trang cung cấp UTA-RLDD: <https://sites.google.com/view/utarldd/home>
- Mô tả DROZY: <https://www.drozy.ulg.ac.be/>
- Bản ghi ORBi DROZY: <https://orbi.uliege.be/handle/2268/191620>
- Thỏa thuận giấy phép DROZY: <https://orbi.uliege.be/bitstream/2268/191620/5/DROZY-LicenseAgreement-20180718.pdf>

## Hành động còn lại của chủ sở hữu / người review

1. Lưu giữ bằng chứng đã điền biểu mẫu truy cập và tuân thủ điều khoản NITYMED ngoài Git.
2. Thu thập ánh xạ người tham gia từ nhà cung cấp nếu có, hoặc ghi rõ không thể bảo đảm tách độc lập theo người.
3. Chú thích độc lập thời điểm bắt đầu/kết thúc sự kiện theo media time và rà soát chéo các nhãn đó.
4. Phê duyệt và đóng băng protocol đánh giá trước khi chấm điểm tập held-out.

Việc thu thập video tình nguyện viên vẫn không được phép và không cần thiết trong khi đang đánh giá theo luồng dữ liệu công khai này. Chỉ riêng việc tải dữ liệu chưa đồng nghĩa với được phép chấm điểm cuối.
