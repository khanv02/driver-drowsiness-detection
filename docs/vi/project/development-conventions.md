# Quy ước phát triển

Tài liệu này định nghĩa các quy ước nền tảng (Phase 1) về cấu hình, kiểm thử, dữ liệu cục bộ, artifact sinh tự động và quy trình thực thi task có thể khôi phục. Tài liệu này không mặc nhiên phê duyệt ngưỡng nghiên cứu hay khẳng định dữ liệu/model/kết quả đã sẵn có.

## Cấu hình

- `configs/config.yaml` chứa mặc định chạy cục bộ. Các giá trị số chỉ là điểm khởi đầu cho phát triển và demo, không phải ngưỡng an toàn đã kiểm chứng hay kết quả nghiên cứu đo đạc được.
- `src/drowsyalert/utils/config.py` là ranh giới kiểm tra cấu hình có định kiểu. Mọi trường lạ, số không hữu hạn/không dương, tỷ lệ ngoài `(0, 1]`, số nguyên không hợp lệ hoặc cửa sổ thời gian mâu thuẫn đều phải bị từ chối.
- Đường dẫn trong cấu hình được phân giải từ thư mục gốc repository. Thông tin xác thực, mã định danh người tham gia, đường dẫn tuyệt đối chứa dữ liệu cá nhân và bí mật theo máy không được phép đưa vào cấu hình lưu trong Git.
- Mỗi thí nghiệm phải ghi đầy đủ cấu hình đã phân giải, gồm phương pháp, nguồn trạng thái mắt, ngưỡng, cửa sổ, quy tắc gap/coverage, chính sách timestamp, quy tắc khớp sự kiện, trạng thái âm thanh và định danh dữ liệu/model/mã nguồn.
- Các tùy chọn hiển thị, headless và mute có thể thay đổi tác dụng phụ nhưng tuyệt đối không được làm thay đổi quyết định thuật toán.

## Tổ chức kiểm thử

| Hành vi | File test chính | Độ phủ bắt buộc |
|---|---|---|
| Cấu hình và tác dụng phụ âm thanh | `tests/test_alerts_config.py`, `tests/test_alerts.py` | Cấu hình lỗi, thiếu file âm thanh, mute, cooldown, dừng phát |
| Hình học, landmark EAR và tính hợp lệ | `tests/test_detection.py`, `tests/test_eye_state.py` | Trường hợp chuẩn, biên, sai định dạng, mất mặt, mắt không hợp lệ |
| Hành vi theo timestamp và quyết định | `tests/test_temporal.py`, `tests/test_decision.py` | Timestamp không đều, khoảng trống, coverage, thời gian nhắm, ngưỡng, trạng thái `UNKNOWN` |
| Dữ liệu CNN và ranh giới suy luận | `tests/test_cnn_dataset.py`, `tests/test_cnn_inference.py`, `tests/test_cnn_metrics.py`, `tests/test_cnn_training.py` | Ánh xạ nhãn, chia tập, tiền xử lý, tương thích checkpoint, vùng bất định |
| Tích hợp nguồn và pipeline | `tests/test_source.py`, `tests/test_pipeline.py`, `tests/test_cli.py`, `tests/test_overlay.py` | Trừu tượng hóa camera/video, EOF/lỗi đọc, timestamp, replay tái lập |
| Metric thí nghiệm và xuất bảng | `tests/test_experiment_metrics.py`, `tests/test_result_export.py` | Khớp sự kiện, báo giả, bỏ sót, coverage, độ trễ, xuất bảng tất định |

Kiểm thử hành vi lõi phải bao gồm cả đầu vào chuẩn, giá trị biên và đầu vào không hợp lệ. Các kiểm tra phụ thuộc phần cứng webcam/âm thanh được ghi tách riêng trong [verification.md](verification.md); một kiểm tra thủ công bị bỏ qua không bao giờ được báo cáo là đạt. Lệnh huấn luyện dài và đánh giá tập test held-out không nằm trong đường chạy unit test nhanh.

## Dữ liệu, model và đầu ra

- `data/raw/` lưu dữ liệu gốc tải về; `data/processed/` lưu mẫu/manifest dẫn xuất; `data/volunteer/` lưu dữ liệu tình nguyện viên có đồng thuận. Dữ liệu thô/riêng tư không bao giờ đưa lên Git.
- `models/pretrained/` lưu tài nguyên mặt/thị giác tải về; `models/checkpoints/` lưu checkpoint đã train kèm metadata; `models/exported/` lưu bản xuất có thể phân phối khi giấy phép cho phép.
- `outputs/results/`, `outputs/figures/` và `outputs/logs/` lưu artifact sinh tự động. Kết quả công bố phải truy vết được tới định danh run/cấu hình/dữ liệu/model bất biến.
- Các file README được theo dõi trong Git mô tả vị trí đặt file và xuất xứ; `.gitkeep` giữ thư mục rỗng. Sự tồn tại của chúng không phải bằng chứng rằng dữ liệu hay model đã có mặt.
- Thu thập dữ liệu tình nguyện viên bắt buộc phải có quyết định đồng thuận/quản trị `G0-09` trước khi ghi hình. Sử dụng dataset đòi hỏi nguồn, giấy phép, nhãn và protocol chia tập đã xác minh.

File `.gitignore` ở gốc loại trừ môi trường cục bộ, thông tin xác thực, dữ liệu thô/xử lý/tình nguyện viên, file model tải/train, đầu ra sinh tự động, cache và công cụ theo dõi thí nghiệm trong khi vẫn giữ README và `.gitkeep`.

## Quy trình task và nhánh Git

- Chia mỗi gói công việc cha thành các task con nhỏ trước khi triển khai.
- Mỗi task con ghi rõ task cha, phụ thuộc, phạm vi file ảnh hưởng, cách xác minh và nhánh khôi phục.
- Các nhánh giai đoạn lịch sử (`feature/001-drowsyalert`, `task/T-###-slug`, `phase/*`) đã được hợp nhất vào `main`; với công việc mới, tạo nhánh ngắn hạn từ `main`.
- Rà soát diff gọn và bằng chứng xác minh trước khi merge nhánh task.
- Khôi phục bằng cách bỏ nhánh task chưa merge hoặc revert commit của nó; không viết lại lịch sử nhánh dùng chung hay reset phá hủy làm thao tác thường lệ.

## Lệnh kiểm tra Phase 1

Các lệnh sau kiểm tra chính sách loại trừ mà không cần tạo dữ liệu riêng tư:

```powershell
git check-ignore -v data/private-placeholder.mp4
git check-ignore -v models/checkpoints/private-placeholder.pt
git check-ignore -v outputs/results/private-placeholder.csv
```

Cả ba đường dẫn đều phải bị `.gitignore` ở gốc bỏ qua.

**Đã xác minh 2026-10-26:** `git check-ignore -v` khớp `data/private-placeholder.mp4` với `/data/**`, `models/checkpoints/private-placeholder.pt` với `/models/**` và `outputs/results/private-placeholder.csv` với `/outputs/**`. Không có file giữ chỗ nào được tạo ra.
