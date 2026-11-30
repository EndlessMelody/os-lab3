# Bàn giao 4.2 — vmprint

Bảo Trân bàn giao code và log tại `69ceb9d`. Rà soát ngày 30/11/2026 xác nhận test
riêng đạt từ source sạch. Đợt bổ sung chuẩn hóa indent của hook trong exec và tạo
công cụ đối chiếu output với ELF thật; không thay thuật toán đã đạt.

`vmprint_entries` duyệt 512 PTE theo index tăng dần, bỏ PTE thiếu `PTE_V`, in index,
giá trị PTE và `PTE2PA`, dùng số nhóm ` ..` để biểu diễn độ sâu. Entry không có
R/W/X là bảng con; entry có ít nhất một bit R/W/X là leaf và không được duyệt như
địa chỉ page table. `vmprint` không thay đổi PTE. Hook gọi sau khi exec cập nhật
ảnh mới, ngay trước `return argc`, chỉ khi PID bằng 1.

## Đối chiếu từng leaf

`tools/analyze-vmprint.py` kiểm tra toàn bộ dòng PTE, thứ tự/độ sâu, phép PTE2PA,
tập leaf và quyền V/R/W/X/U so với `user/_init` cùng cấu hình hai trang stack.
Bản branch riêng có 11 entry hợp lệ và 7 leaf, vì chưa merge shared page 4.1.
[Bảng VA/PA/PTE/flags thực tế](evidence/lab3-vmprint/leaves.md) và
[context kiểm tra](evidence/lab3-vmprint/context.json) được lưu cùng source commit.

- VA 0: text/rodata, user đọc/thực thi, không ghi.
- VA 0x1000: data/BSS, user đọc/ghi, không thực thi.
- VA 0x2000: guard, có mapping vật lý nhưng không PTE_U nên user không truy cập.
- VA 0x3000 và 0x4000: hai trang user stack đọc/ghi. Đây là cấu hình kế thừa Lab 1–2.
- TRAPFRAME: kernel đọc/ghi, không PTE_U, chứa thanh ghi để chuyển user/kernel.
- TRAMPOLINE: kernel đọc/thực thi, không PTE_U, code chuyển bảng trang/trap return.

Sau khi tích hợp 4.1 sẽ có thêm leaf USYSCALL ở VA 0x3fffffd000, user chỉ đọc PID.
Báo cáo cuối dùng output mới trên source tích hợp, không tái sử dụng PA của lần
chạy branch riêng: địa chỉ vật lý phụ thuộc lần cấp phát và có thể đổi.

Người review theo phân công là Nhựt Duy. Rà soát kỹ thuật ở đây không xác nhận
review cá nhân hay việc mỗi thành viên đã đọc bản báo cáo. Bước tích hợp code,
chấm toàn bài và báo cáo PDF được tiếp tục trên nhánh tích hợp.
