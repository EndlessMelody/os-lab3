# Lab 3 — Tiến độ sau rà soát ngày 30/11/2026

Căn cứ: [phân công](Lab3_PageTable_PhanCong.html), [rà soát branch](docs/lab03/REVIEW.md)
và [context source tích hợp](docs/lab03/validation/context.json).

## Code và kiểm thử

- [x] Đăng Khoa: shared PID page, quyền user chỉ đọc, fork/exec/exit và rollback; 8 nhóm test PASS.
- [x] Bảo Trân: vmprint đệ quy, defs.h/exec hook, format và giải thích từng leaf.
- [x] Nhựt Duy: pgaccess/PTE_A, kiểm tra tham số, mask/copyout và xóa A; 7 nhóm test PASS.
- [x] Kiểm tra lại từng branch từ source sạch; giữ code và lịch sử commit của thành viên.
- [x] Bổ sung kiểm tra biên/log/report notes còn thiếu trên nhánh vmprint và pgaccess.
- [x] Rà soát kỹ thuật ba phần, xử lý conflict Makefile và tích hợp vào main.
- [x] Clean build, make grade 100/100 nội bộ và pgtbltest chạy chung.
- [x] 33 nhóm hồi quy Lab 1–2, 60 bài usertests -q và phân tích 8 leaf PASS.
- [x] Bật CI chấm toàn bài tự động sau tích hợp.

## Báo cáo

- [x] Soạn nội dung 4.1, 4.2, 4.3, môi trường, kết quả thực tế, khó khăn và giới hạn.
- [x] Có answers-pgtbl.txt, gồm câu hỏi shared page và giải thích các leaf.
- [x] Dựng PDF `24120293_24120347_24120468_Report.pdf` cùng source LaTeX và hướng dẫn tái hiện.
- [ ] Mỗi thành viên đọc lại phần mình, xác nhận nội dung và review chéo cá nhân theo phân công.

## Đóng gói và nộp — giai đoạn tiếp theo

- [ ] Đăng Khoa: source ZIP đã make clean từ đúng commit cuối.
- [ ] Nhựt Duy: patch từ lab3-base, kiểm tra tái dựng source, thư mục Realease/ và Source/.
- [ ] Kiểm tra ZIP ngoài, checksums, PDF và đáp án; dùng MSSV tăng dần 24120293_24120347_24120468.
- [ ] Xác nhận hạn/người nộp Moodle, upload và kiểm tra kết quả nộp.

Review kỹ thuật trong đợt này không được ghi thành review cá nhân của thành viên
khi chưa có xác nhận. Chưa thực hiện upload Moodle.
