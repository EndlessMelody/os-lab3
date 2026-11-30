# Rà soát toàn bộ branch — 30/11/2026

## Kết luận

Cả ba branch đã có code cho phần được giao và đều đạt test chức năng khi dựng
source riêng từ archive sạch. Các mục chưa đủ là test biên/log của pgaccess,
phân tích leaf và bước tích hợp/báo cáo. Đã bổ sung các mục này, merge giữ lịch sử
và kiểm tra toàn bộ trên commit **`35ddb13202f161a5a0b046f30a4f505bea2861c7`**.
Không phát hiện lỗi chức năng trong các trường hợp đã chạy; không tự ghi nhận một
lỗi chỉ vì handler pgaccess không có thêm fence trùng với userret.

| Branch | Bản thành viên gửi | Kết quả trước bổ sung | Hoàn thiện |
|---|---|---|---|
| lab3-ugetpid | b3254f9 / code cf9756f | 8/8 test riêng | Giữ nguyên implementation; kiểm tra lại sau tích hợp |
| lab3-vmprint | 69ceb9d | Test vmprint PASS, có output | Chuẩn hóa indent; phân tích từng leaf đối chiếu ELF; handoff 36a502d |
| lab3-pgaccess | 6293821 | pgtbltest pgaccess PASS | 7 nhóm kiểm tra biên, atomicity, fork, trace; handoff 3020521 |

[Audit từ source sạch](validation/branch-audit.json) lưu commit gốc, lệnh và exit
code. Bổ sung test không được ghi thành đóng góp code kernel gốc của thành viên
khác. Các commit gốc đều là tổ tiên của source tích hợp.

## Các điểm đã kiểm tra

- USYSCALL: PTE_U/R, không W/X; mỗi process có trang riêng; padding được xóa;
  exec dùng lại trang; freeproc sở hữu việc free; lỗi cấp phát không rò rỉ.
- vmprint: bỏ invalid PTE; duyệt non-leaf khi không có R/W/X; không sửa bảng;
  hook chỉ PID 1; in index/PTE/PA theo đúng độ sâu. Bản tích hợp có 8 leaf,
  kể cả hai stack pages và USYSCALL; [bảng giải thích](validation/leaf-analysis.md).
- pgaccess: count 1–32, base căn trang, giới hạn MAXVA/p->sz chống tràn, PTE user/leaf;
  toàn bộ output writable. Chỉ copy và xóa A sau khi validation hoàn tất; syscall
  lỗi không làm mất lịch sử. userret có sfence.vma trước khi user chạy lại.
- Merge: chỉ conflict Makefile tại hai helper/check targets và `.PHONY`; giữ đủ
  cả ugetpidcheck và pgaccesscheck. Không ghi đè code của thành viên.

## Kiểm tra tích hợp

`python3 tools/verify-lab03.py --full` đạt 10 bước, không có runtime source thay
đổi trong khi chạy. [Context và source hashes](validation/context.json),
[checksums minh chứng](validation/SHA256SUMS.json):

| Suite | Kết quả |
|---|---|
| Clean build | PASS |
| Page Table, gồm combined pgtbltest | 4/4 nhóm, 100/100 nội bộ |
| ugetpid mở rộng | 8/8 nhóm, 100/100 |
| pgaccess mở rộng | 7/7 nhóm, 100/100 |
| Hồi quy Lab 1 / trace / Lab 2 | 17 / 7 / 9 nhóm PASS |
| xv6 usertests -q | 60 bài, ALL TESTS PASSED |
| ELF/layout vmprint | 12 entry, 8 leaf, PASS |

Sau tích hợp, CI chấm Page Table tự động, không còn bước bật thủ công của giai
đoạn scaffold. [CI source 35ddb13](https://github.com/EndlessMelody/os-lab3/actions/runs/46349869848)
đã đạt cả hai job regression và pgtbl. Source báo cáo được kiểm tra bằng hash với source đã chạy test;
các commit báo cáo sau đó không thay runtime đã xác minh.

## Báo cáo và phần còn lại

[Báo cáo PDF](../../24120293_24120347_24120468_Report.pdf) đã được dựng từ minh chứng
này; [REPORT.md](REPORT.md) ghi cách tái hiện. answers-pgtbl.txt có câu trả lời về
shared page và giải thích các leaf.

Đây là rà soát kỹ thuật theo yêu cầu leader; không xác nhận thay các thành viên
rằng review chéo cá nhân hoặc việc đọc báo cáo đã có biên bản. Việc đóng gói
source ZIP/patch, kiểm tra archive cuối và nộp Moodle vẫn thuộc giai đoạn bàn giao
sau báo cáo; đợt này chưa upload hay thay đổi quyền cộng tác viên/branch protection.
