# Lab 3 — Quy ước branch và tích hợp

Repository: https://github.com/EndlessMelody/os-lab3. Cập nhật 30/11/2026:
`main` đã tích hợp đủ ba phần, nguồn kiểm thử là `35ddb13`.
Xem [rà soát kỹ thuật](REVIEW.md), [báo cáo](REPORT.md) và [checklist](../../Task.md).

| Thành viên | Branch | Phần chính | Người review theo phân công |
|---|---|---|---|
| Đăng Khoa | lab3-ugetpid | ugetpid | Bảo Trân |
| Bảo Trân | lab3-vmprint | vmprint; tích hợp/báo cáo | Nhựt Duy |
| Nhựt Duy | lab3-pgaccess | pgaccess; patch/check gói nộp | Đăng Khoa |

Mốc ban đầu của cả ba branch là `lab3-start`; bản đầy đủ hiện ở main. Để sửa tiếp:

```sh
git fetch origin
git switch lab3-vmprint  # Chọn branch của người thực hiện.
git merge origin/main
# Implement, test và commit phần thay đổi.
git push origin HEAD
```

Mở PR về main, kèm lệnh và output test. Giữ lịch sử commit, không force-push
branch dùng chung, không sửa tay user/usys.S. File dễ conflict: Makefile,
proc.c/proc.h, vm.c/defs.h, riscv.h, sysproc.c/syscall.c và user/user.h.

## Giao diện đã tích hợp

- Giữ IDs Lab 2: trace 22, sysinfo 23, ptree 24; pgaccess 25 có dispatch và tên trace.
- `USYSCALL = TRAPFRAME - PGSIZE`, struct usyscall chứa PID. Process sở hữu trang;
  user chỉ đọc. Fork nhận trang mới; exec dùng lại trang cũ.
- `vmprint(pagetable_t)` chỉ đọc cây, in PTE valid; exec gọi khi PID = 1.
- `pgaccess(void *base, int npages, void *mask)` trả 0/-1, base căn trang,
  1 <= npages <= 32; mask uint 32 bit. Vùng quét và buffer trong logical user memory,
  PTE hợp lệ; output writable. Query lỗi không tiêu thụ A bits.
- `PTE_A` bit 6; userret có sfence.vma trước khi trở về user. Cấu hình LAB=pgtbl,
  hai user stack pages kế thừa được giữ nguyên.

## Kiểm thử và báo cáo

`make grade`, `make check-ugetpid`, `make check-pgaccess` chạy test phần mới.
`python3 tools/verify-lab03.py --full` chạy cả clean build, hồi quy và kernel quick.
Tắt QEMU tương tác; các suite dùng chung fs.img/cổng GDB và phải chạy tuần tự.
CI của source tích hợp chạy cả hồi quy, test biên và job Page Table tự động.

Log sinh tự động nằm ở artifacts; chỉ commit minh chứng được chọn trong docs/lab03.
Bản báo cáo hiện có không thay xác nhận cá nhân của từng thành viên. Quy tắc review
ở đây là quy ước nhóm, chưa phải branch protection trên GitHub.
