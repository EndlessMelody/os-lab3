# Báo cáo Lab 3

PDF: [24120293_24120347_24120468_Report.pdf](../../24120293_24120347_24120468_Report.pdf).
Source biên tập: [OS3Lab_Report.tex](../../OS3Lab_Report.tex), kế thừa bố cục Lab 2,
logo và MSSV của cùng nhóm. Ngày báo cáo: 30/11/2026.

Báo cáo dùng source runtime `35ddb13`, đã tích hợp ba phần và được kiểm tra đầy đủ.
Context/manifest và log ở [validation](validation/context.json). Nội dung bao gồm
quyền/vòng đời USYSCALL, toàn bộ leaf của init, giao diện/biên/atomicity/TLB của
pgaccess, kết quả, giới hạn và đóng góp đối chiếu được bằng commit.

## Dựng lại

Cần Python 3 và Tectonic (lần dựng này dùng 0.17.0). Từ root repo:

```sh
python3 tools/build-lab03-report.py --tectonic /path/to/tectonic
```

Nếu tectonic đã có trên PATH thì bỏ tùy chọn. `--prepare-only` chỉ tạo lại
report-data.tex, report-vmprint.txt và report-tests.txt trong docs/lab03.
Script từ chối dựng nếu runtime đang khác source đã kiểm tra, log bị sửa hoặc
context chưa có đủ 10 bước thành công. Dữ liệu/version/commit và bảng leaf được
sinh từ minh chứng, không nhập lại PA hay kết quả bằng tay.

Đầu ra trung gian ở artifacts/report-build; chỉ PDF với tên MSSV được giữ ở root.
Để tạo minh chứng mới khi code thay đổi, commit runtime trước rồi chạy
`python3 tools/verify-lab03.py --full`; chọn lại log/manifest tương ứng trước khi
cập nhật báo cáo. Không dùng bản PDF này để mô tả một source đã sửa mà chưa kiểm tra.

Bản báo cáo không xác nhận thay từng thành viên rằng họ đã review/đọc chéo; chưa
phải xác nhận đã đóng gói hay nộp Moodle. Checklist bàn giao nằm ở [Task.md](../../Task.md).

PDF cuối có 7 trang; kiểm tra text/biên trang, glyph tiếng Việt và bố cục thực tế
đã đạt. [Kết quả kiểm tra PDF](report-validation/validation.json) lưu SHA256 của
PDF/source và log compiler; không có Overfull box hay Missing character.
