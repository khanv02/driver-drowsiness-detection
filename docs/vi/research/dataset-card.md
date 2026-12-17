# Thẻ dataset CEW

## Mục đích và nội dung

CEW (Closed Eyes in the Wild) được dùng cho bài toán phân loại ảnh crop mắt mở/nhắm. Đây là dữ liệu ảnh, không có timeline sự kiện video để đánh giá độ trễ cảnh báo, báo giả theo thời gian hoặc phát hiện buồn ngủ trên video.

## Nguồn và điều khoản

Nguồn, trang chính thức, phiên bản tải, giấy phép/điều khoản và hash archive phải được lưu trong hồ sơ thu nhận. Tuân thủ điều khoản nghiên cứu, phi thương mại và không phân phối lại theo nguồn. Dự án không tự động tải dataset; người dùng tự thu nhận và giữ dữ liệu dưới `data/` bị Git bỏ qua.

## Chuẩn bị và chia tập

Ghi nhận cấu trúc thư mục, quy tắc nhãn, số ảnh và lỗi dữ liệu trong manifest. Loại bản trùng hoặc ảnh lỗi theo quy tắc có thể tái lập. Khi có metadata người/phiên, chia nhóm theo người/phiên để tránh leakage; nếu thiếu metadata, không tuyên bố split độc lập người. Đóng băng train/validation/test trước huấn luyện; chỉ dùng validation chọn cấu hình, test dùng một lần cho đánh giá cuối.

## Kết quả và giới hạn

CEW test được báo cáo cho phân loại ảnh mắt: 728 ảnh, accuracy 0.907967 và macro F1 0.907904. Các số liệu này không phải hiệu suất phát hiện buồn ngủ trên video, bằng chứng an toàn đường bộ hay bảo đảm khái quát sang tài xế thực tế. Không commit ảnh/dataset hoặc dữ liệu cá nhân.

## Tập dữ liệu ứng viên hậu-MVP / thứ cấp (Đã kiểm toán)

Hai bộ dữ liệu Hugging Face do người dùng cung cấp dưới đây đã được kiểm toán chỉ cho mục đích thử nghiệm đối chứng ảnh ngoài (external-image ablation) hậu-MVP:

- **`akahana/Driver-Drowsiness-Dataset`**: <https://huggingface.co/datasets/akahana/Driver-Drowsiness-Dataset>
  - Quy mô / định dạng: khoảng 41.800 dòng ảnh tĩnh ở định dạng Parquet.
  - Giấy phép / xuất xứ: `Apache-2.0` được dẫn trong các model card tinh chỉnh phía sau, nhưng cần xác minh nguồn gốc và nội dung dataset card chính xác trước khi sử dụng hoặc phân phối lại.
- **`n7i5x9/driver-drowsiness-dataset`**: <https://huggingface.co/datasets/n7i5x9/driver-drowsiness-dataset>
  - Quy mô / định dạng: 10K–100K dòng ảnh tĩnh ở định dạng Parquet.
  - Giấy phép / xuất xứ: sử dụng giấy phép tùy chỉnh hoặc kế thừa cần được xác minh trực tiếp trên trang kho Hugging Face trước khi sử dụng.

**Ràng buộc theo thời gian của SRS DR-003 và đóng băng G3:** Cả hai bộ dữ liệu trên đều là **tập ảnh tĩnh**, không có nhãn sự kiện định vị theo thời gian trên video. Theo SRS `DR-003`, ảnh tĩnh **không thể** thay thế video NITYMED có timestamp để đánh giá PERCLOS theo thời gian, nhắm mắt kéo dài hay độ trễ cảnh báo. Bộ CEW và checkpoint đã đánh giá vẫn giữ nguyên đóng băng cho mốc G3 (`0.907967` Accuracy trên `728` ảnh); hai nguồn Hugging Face này chỉ được ghi nhận như ứng viên tùy chọn cho thí nghiệm ảnh ngoài sau MVP.
