# Thẻ Dataset Trạng Thái Mắt (CEW)

Trạng thái: **Đã xác minh giải nén CEW và manifest chia tập; được duyệt cho huấn luyện nghiên cứu học thuật**
Ngày rà soát: 2026-10-26

Tài liệu này ghi nhận thẩm quyền sử dụng dữ liệu tách biệt với mức sẵn sàng mã nguồn. Repository không tự động tải, phân phối lại hay commit bất kỳ dataset nào.

## Nguồn được chọn: Closed Eyes in the Wild (CEW)

- Trang chính thức: <https://parnec.nuaa.edu.cn/_upload/tpl/02/db/731/template731/pages/xtan/ClosedEyeDatabases.html>
- Mô tả công bố: `2.423` đối tượng (`1.192` mẫu nhắm mắt và `1.231` mẫu mở mắt).
- Kích thước vùng mắt phân phối theo mô tả: `24 x 24` pixel.
- Phạm vi được phép theo nhà phát hành: chỉ dùng cho nghiên cứu và phi thương mại.
- Yêu cầu bắt buộc từ nhà phát hành: không phân phối lại cơ sở dữ liệu và phải trích dẫn công trình CEW khi sử dụng.
- Phạm vi dự án: chỉ phục vụ prototype nghiên cứu đại học; không dùng cho thương mại.
- Thu nhận: chủ dự án tự tải gói ảnh mắt từ trang chính thức và giải nén vào `data/raw/cew/`. Dữ liệu gốc luôn nằm ngoài Git.

`T-075` đã xác minh bản giải nén do chủ dự án cung cấp, định danh nguồn/tệp, số lượng cục bộ, khả năng đọc ảnh và ánh xạ nhãn trước khi huấn luyện. Manifest chia tập và kết quả phân loại held-out được ghi trong [verification.md](../project/verification.md); checkpoint và dataset gốc giữ cục bộ (bị Git bỏ qua).

### Quy tắc nhãn và chia tập

- `open` ánh xạ thành lớp `0`; `closed` ánh xạ thành lớp `1`.
- Các tệp mơ hồ, lỗi đọc hoặc thiếu nhãn đều bị loại và đếm riêng.
- Đường dẫn tương đối gốc và mã băm nội dung được giữ trong manifest sinh ra.
- Tên file mắt trái/phải của CEW dùng chung phần gốc khuôn mặt. Cả hai vùng mắt của cùng một đối tượng công bố được xếp vào chung một nhóm; ảnh trùng chính xác hoặc gần trùng cũng được liên kết cùng nhóm.
- Seed tất định là `42`. Mục tiêu chia `70%` train, `15%` validation và `15%` test; mọi split bắt buộc phải có đủ cả hai lớp.
- Chọn mô hình/checkpoint chỉ dùng train và validation. Tập test được đánh giá đúng một lần sau khi mô hình và ngưỡng quyết định đã đóng băng.
- Mô tả chính thức nêu `2.423` ví dụ là các đối tượng, nhưng gói tải về không có bảng mã người riêng. Gom nhóm theo cặp tên file giúp ngăn rò rỉ trực tiếp trái/phải; tuy nhiên không thể kiểm toán độc lập danh tính vượt ngoài cặp tên file và giới hạn này phải đi kèm mọi kết quả.

### Giới hạn miền dữ liệu đã biết

Nhà phát hành mô tả mẫu nhắm mắt được thu thập từ internet còn mẫu mở mắt được chọn từ bộ LFW. Điều này tạo nguy cơ nhiễu ghép nguồn – lớp (class/source confound). CEW phù hợp để kiểm chứng luồng kỹ thuật và làm baseline học thuật có tài liệu hóa, nhưng tự thân không chứng minh khả năng tổng quát hóa trên xe thật hay phát hiện buồn ngủ theo thời gian.

## Nguồn bị từ chối: Kaggle `dheerajperumandla/drowsiness-dataset`

- Trang nguồn: <https://www.kaggle.com/datasets/dheerajperumandla/drowsiness-dataset>
- Metadata kiểm tra ngày 2026-10-26 ghi phiên bản 1, cập nhật 2020-09-27, giấy phép `Unknown`.
- Quyết định: từ chối sử dụng trong dự án cho tới khi có sự cho phép rõ ràng hoặc giấy phép hợp lệ từ chủ sở hữu quyền.
- Script tải tự động cũ đã bị gỡ để tránh ngụ ý có quyền phân phối khi metadata không xác lập điều đó.

## Phương án thay thế cần xác nhận quyền: MRL Eye Dataset

- Trang chính thức: <https://mrl.cs.vsb.cz/eyedataset.html>
- Mô tả chính thức báo cáo `84.898` ảnh mắt hồng ngoại từ `37` người, mã hóa thông tin người, trạng thái mắt, kính, ánh sáng và cảm biến ngay trong tên file.
- Bộ này rất hấp dẫn cho chia tập tách người (`subject-disjoint`), nhưng lần rà soát này chưa thu được điều khoản tái sử dụng tường minh từ trang chính thức nên chưa chọn nếu chưa có xác nhận bằng văn bản của giảng viên hướng dẫn.

## Hồ sơ nghiệm thu cục bộ `T-075`

Được chấp nhận ngày 2026-10-26 sau khi chủ dự án cung cấp bản giải nén CEW chính thức và ghi nhận điều kiện chỉ nghiên cứu / phi thương mại / không phân phối lại.

- Trang nguồn: trang CEW chính thức ở trên; bộ dữ liệu không có số phiên bản tường minh nên định danh thu nhận là mã băm cây giải nén đã xác minh.
- Gói nén gốc: không lưu lại trong `data/raw/cew/`, nên tên file nén, kích thước byte và hash gói nén không khả dụng (ghi nhận giới hạn thay vì suy đoán).
- Gói được chọn: `data/raw/cew/dataset_B_Eye_Images/`.
- Thư mục nhãn: `openLeftEyes` và `openRightEyes` ánh xạ thành `open` (`0`); `closedLeftEyes` và `closedRightEyes` ánh xạ thành `closed` (`1`).
- SHA-256 cây đầu vào: `4e9ebee01647d80f9679f8b71d3d5a32b3ebb4968c6bce0ca51491db13883a53`.
- Đầu vào thực tế: `4.846` ảnh đọc được, `0` ảnh lỗi, `0` thiếu nhãn, `0` trùng lặp chính xác bị loại; gồm `2.462` mẫu mở và `2.384` mẫu nhắm.
- Gom nhóm: `2.423` nhóm cặp khuôn mặt nguồn theo tên file; mắt trái và phải luôn đi cùng nhau.
- Train: `3.392` ảnh / `1.696` nhóm (`1.700` mở, `1.692` nhắm).
- Validation: `726` ảnh / `363` nhóm (`386` mở, `340` nhắm).
- Test: `728` ảnh / `364` nhóm (`376` mở, `352` nhắm).
- SHA-256 `manifest.csv`: `42ebc450eba138301f13df4cd06736b31dab20b7d2fa55464251ed87c765c58f`.
- SHA-256 `dataset.json`: `1e7ade37a93f42005a0cdc30d679500269f06666744919fcfc1555bcc6344649`.
- Manifest đã vượt qua kiểm tra schema, nhãn nhị phân, hash, tách nhóm và đủ cả hai lớp ở mọi split; được duyệt cho nghiên cứu đại học đã ghi nhận.

`T-075` hoàn tất. Các kiểm tra tổng hợp chỉ là bằng chứng kỹ thuật và không được gộp vào kết quả Accuracy CEW cuối cùng.

## Bộ dữ liệu ứng viên thứ cấp hậu-MVP (Đã kiểm toán)

Hai bộ dữ liệu Hugging Face do người dùng đề xuất đã được kiểm toán chỉ cho mục đích thử nghiệm mở rộng ảnh ngoài miền hậu-MVP:

- **`akahana/Driver-Drowsiness-Dataset`**: <https://huggingface.co/datasets/akahana/Driver-Drowsiness-Dataset>
  - Cấu trúc ghi nhận: khoảng `41.800` dòng ảnh tĩnh ở định dạng Parquet.
  - Tình trạng giấy phép / xuất xứ: thẻ mô hình fine-tune hạ nguồn có nhắc `Apache-2.0`, nhưng cần xác minh nguồn gốc thượng nguồn và dataset card trước khi huấn luyện hay phân phối lại.
- **`n7i5x9/driver-drowsiness-dataset`**: <https://huggingface.co/datasets/n7i5x9/driver-drowsiness-dataset>
  - Cấu trúc ghi nhận: khoảng `10K–100K` dòng ảnh tĩnh ở định dạng Parquet.
  - Tình trạng giấy phép / xuất xứ: điều khoản giấy phép tùy chỉnh/kế thừa chưa tự chứa đầy đủ, cần kiểm tra trực tiếp trên trang Hugging Face trước khi dùng.

**Ràng buộc thời gian SRS `DR-003` và đóng băng G3:** Cả hai bộ đều là **dataset ảnh tĩnh** không có nhãn sự kiện định vị theo thời gian video. Theo SRS `DR-003`, dataset ảnh tĩnh **không thể** thay thế video có timestamp của NITYMED để đánh giá PERCLOS, nhắm mắt kéo dài hay độ trễ cảnh báo. Bộ CEW và checkpoint held-out vẫn được giữ đóng băng cho baseline G3 (`0.907967` Accuracy trên `728` ảnh); hai nguồn Hugging Face này chỉ là ứng viên ablation hậu-MVP.
