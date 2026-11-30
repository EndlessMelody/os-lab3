# OS Lab 3 — Page Table

Repository: **https://github.com/EndlessMelody/os-lab3**. `main` đã tích hợp đủ
`ugetpid`, `vmprint` và `pgaccess`, giữ lịch sử các branch thành viên và code Lab 1–2.
Source được kiểm tra đầy đủ: **`35ddb13`**, ngày **30/11/2026**.

- [Báo cáo PDF](24120293_24120347_24120468_Report.pdf) và [source LaTeX](OS3Lab_Report.tex).
- [Kết quả rà soát các branch và tích hợp](docs/lab03/REVIEW.md).
- [Cách dựng lại báo cáo, log và kiểm tra PDF](docs/lab03/REPORT.md).
- [Đề chính thức](Lab3_OS_PageTable.pdf), [hướng dẫn](<Hướng dẫn project 3 - PageTable.pdf>), [phân công](Lab3_PageTable_PhanCong.html).
- [Quy ước nhóm](docs/lab03/TEAM.md), [checklist](Task.md), [baseline và cách lấy tài nguyên cũ](docs/lab03/BASELINE.md).

## Build và chạy

Linux/WSL với RISC-V GCC/binutils, QEMU, GDB, Make, Perl và Python 3. Trên Ubuntu:

```sh
sudo apt update
sudo apt install build-essential gcc-riscv64-linux-gnu binutils-riscv64-linux-gnu qemu-system-misc gdb-multiarch perl python3
git clone https://github.com/EndlessMelody/os-lab3.git
cd os-lab3
make -j4 kernel/kernel fs.img
make qemu
```

Thoát QEMU bằng `Ctrl-a`, rồi `x`. Trong xv6, chạy `pgtbltest`: cả ugetpid và
pgaccess phải OK. `vmprint` tự in bảng trang init lúc boot. Giữ `LAB=pgtbl` và
hai user stack pages để các tiện ích kế thừa tiếp tục hoạt động.

```sh
make grade                          # Ba yêu cầu và pgtbltest chạy chung.
make check-ugetpid                   # 8 nhóm: fast path, quyền, exec, OOM, cleanup.
make check-pgaccess                  # 7 nhóm: mask, biên, lỗi, fork và trace.
python3 tools/verify-lab03.py --full  # Clean build, tất cả test trên và hồi quy/kernel.
```

Kết quả trên source tích hợp: **Page Table 100/100 nội bộ**, **8/8 ugetpid**,
**7/7 pgaccess**, **33/33 hồi quy Lab 1–2**, **60 bài `usertests -q` đạt**.
Công cụ phân tích xác nhận 8 leaf với VA, quyền và phép PTE2PA khớp ELF/layout.
Đây là test nội bộ theo PDF, không phải điểm chấm chính thức của môn.

CI tự chạy hồi quy, hai suite biên, chấm toàn bài và phân tích leaf. Log local ở
`artifacts/`; minh chứng đã chọn và manifest ở [validation](docs/lab03/validation/context.json).
Các grader dùng chung fs.img và cổng GDB: tắt QEMU tương tác và chạy tuần tự.
Test tạo lại filesystem image, vì vậy dữ liệu tự tạo trong xv6 không được giữ.

## Branch và giao diện

| Thành viên | Branch | Phần chính | Handoff hiện tại |
|---|---|---|---|
| Đăng Khoa | `lab3-ugetpid` | 4.1 · shared PID page | `b3254f9` |
| Bảo Trân | `lab3-vmprint` | 4.2 · vmprint | `36a502d` |
| Nhựt Duy | `lab3-pgaccess` | 4.3 · pgaccess | `3020521` |

Các branch riêng giữ phần bàn giao của từng người; bản chạy đủ ba phần nằm trên
`main`. Khi sửa tiếp trên branch cá nhân, `git fetch origin` rồi
`git merge origin/main` trước khi triển khai, chạy test và mở PR về `main`.

`USYSCALL` là một trang riêng/process, user đọc được nhưng không ghi/thực thi;
process sở hữu trang qua exec. `pgaccess` dùng syscall ID 25, mask `uint` 32 bit,
base căn trang và 1–32 trang trong logical user memory. ID Lab 2 giữ nguyên 22–24.
Chi tiết thiết kế trong [UGETPID](docs/lab03/UGETPID.md), [VMPRINT](docs/lab03/VMPRINT.md)
và [PGACCESS](docs/lab03/PGACCESS.md). Đáp án bổ sung ở [answers-pgtbl.txt](answers-pgtbl.txt).

## Báo cáo và nộp bài

PDF và source LaTeX đã chuẩn bị từ log thực tế; mỗi thành viên vẫn cần đọc lại
phần mình. Chưa xác nhận review cá nhân thay thành viên, chưa đóng gói bộ nộp hay
upload Moodle. [Task.md](Task.md) phân biệt công việc kỹ thuật đã xong với các mục bàn giao còn lại.

Tag `lab3-base` là source Lab 2 trước mọi thay đổi Lab 3; tag `lab3-start` là bộ
khung ban đầu. Patch cuối dùng `lab3-base`, sau khi commit đầy đủ:

```sh
git diff --binary lab3-base HEAD > ../24120293_24120347_24120468.patch
```

Theo đề, ZIP ngoài gồm PDF báo cáo, patch trong **`Realease/`** và source ZIP đã
`make clean` trong `Source/`, kèm đáp án. Tên ZIP dùng MSSV tăng dần:
`24120293_24120347_24120468.zip`. README xv6 và license gốc ở [README](README), [LICENSE](LICENSE).
