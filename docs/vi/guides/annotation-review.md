# Quy trình review chú thích độc lập NITYMED

Quy trình này ghi lại các khoảng thời gian sự kiện quan sát được theo media time của video. Không sử dụng dự đoán của DrowsyAlert, EAR, PERCLOS, MAR hay head pose làm nhãn tham chiếu. Worklist, bản nháp, file chú thích cuối và video đều nằm dưới thư mục `data/` được `.gitignore` bỏ qua.

## 1. Khởi tạo worklist

```powershell
uv run python scripts/annotate_video_events.py init `
  --manifest data/processed/nitymed/video-manifest.csv `
  --worklist data/processed/nitymed/annotation-worklist.csv
```

Các dòng được tạo ra mặc định có giá trị:

- `subject_group=unknown` và `session_group=unknown`;
- `split=unassigned`;
- các trường điều kiện đều là `unknown`;
- `review_status=pending`.

Không suy đoán danh tính người tham gia từ tên file, thư mục giới tính hay nhận diện khuôn mặt tự động. Dùng ánh xạ do nguồn cung cấp hoặc ánh xạ được dự án review độc lập. Phân chia validation/test theo nhóm người tham gia (nếu có) trước khi xuất chính thức; một người hoặc phiên không bao giờ xuất hiện ở cả hai split.

## 2. Review một clip

```powershell
uv run python scripts/annotate_video_events.py review `
  --root data/raw/nitymed/DSM_Dataset-HDTV720 `
  --worklist data/processed/nitymed/annotation-worklist.csv `
  --draft data/processed/nitymed/annotation-draft.csv `
  --clip-id P1042748_720
```

Phím điều khiển trong cửa sổ review:

- Frame đầu tiên mở ở trạng thái tạm dừng; nhấn `Space` khi sẵn sàng. Video phát đúng theo FPS gốc thay vì chạy tối đa tốc độ máy.
- `Space`: tạm dừng / phát tiếp.
- `A` / `D`: tua lùi / tiến 1 giây.
- `1`–`5`: nhấn lần đầu để bắt đầu loại sự kiện hiển thị; nhấn lại cùng phím để đóng khoảng sự kiện. Đổi sang phím khác sẽ đóng khoảng cũ và bắt đầu sự kiện mới tại thời điểm hiện tại.
- `U`: xóa sự kiện vừa ghi gần nhất của clip đó.
- `Q`: lưu và thoát. Khoảng sự kiện chưa đóng sẽ không được lưu.

Thư mục phân loại giúp định hướng hành vi cần xem xét, nhưng tự thân thư mục không phải nhãn bắt đầu/kết thúc. Người review phải tuân thủ hướng dẫn nhãn sự kiện đã đóng băng. Nên có người review thứ hai và đối soát; nếu chỉ có một người review, ghi rõ `single_reviewer` và công bố hạn chế này.

Nếu đã xác định mốc thời gian chính xác bằng trình phát hợp lệ khác, có thể thêm khoảng sự kiện trực tiếp không cần mở cửa sổ GUI:

```powershell
uv run python scripts/annotate_video_events.py add `
  --worklist data/processed/nitymed/annotation-worklist.csv `
  --draft data/processed/nitymed/annotation-draft.csv `
  --clip-id P1042748_720 --start 4.2 --end 6.1 --label yawn
```

## 3. Hoàn thiện metadata và xuất manifest

Chỉ chỉnh sửa bản worklist trong vùng bị Git bỏ qua. Trước khi đổi `review_status=reviewed`, xác nhận lại nhóm người/phiên, `split` và nhãn điều kiện. Lệnh xuất cuối sẽ từ chối các dòng `pending`, split `unassigned`, mốc thời gian vượt giới hạn clip, nguồn nhãn vòng lặp theo detector và rò rỉ split.

```powershell
uv run python scripts/annotate_video_events.py export `
  --worklist data/processed/nitymed/annotation-worklist.csv `
  --draft data/processed/nitymed/annotation-draft.csv `
  --output data/processed/nitymed/annotations.csv `
  --annotator-id reviewer-1 `
  --adjudication single_reviewer `
  --confidence not_provided
```

Không chạy chấm điểm held-out chỉ vì lệnh xuất thành công. Protocol được duyệt, kiểm toán split, review nhãn và hash manifest cũng phải được chốt trước theo `T-126` / `T-139`.
