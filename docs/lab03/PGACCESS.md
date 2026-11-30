# Bàn giao 4.3 — pgaccess / PTE_A

Nhựt Duy bàn giao handler tại `6293821`; bổ sung kiểm tra và minh chứng tại
`ec04af6` theo yêu cầu rà soát ngày 30/11/2026. Người review theo phân công là
Đăng Khoa. Đây là rà soát kỹ thuật thay nhóm, không xác nhận review cá nhân thay
các thành viên.

## Thiết kế đã kiểm tra

`SYS_pgaccess=25` dùng giao diện đã thống nhất: base căn trang, 1–32 trang,
output `uint` 32 bit và giá trị trả về 0/-1. `PTE_A` là bit 6.
Handler kiểm tra phạm vi user theo `p->sz`, giới hạn `MAXVA` và phép trừ chống
tràn trước khi gọi `walk()`. Toàn bộ buffer output phải có PTE valid, user và
writable, kể cả khi 4 byte đi qua hai trang. Trang quét phải valid, user và leaf.
Guard page, buffer read-only và địa chỉ đặc biệt ngoài heap bị từ chối.

Vòng đầu chỉ đọc PTE và thu bit vào mask bằng `1U << i`. Chỉ sau khi mọi kiểm tra
và `copyout()` thành công mới xóa các bit A đã ghi nhận. Do đó, một lời gọi lỗi
không tiêu thụ lịch sử truy cập hoặc ghi một phần mask. xv6 hiện chỉ có một luồng
user cho mỗi process; page table không bị một luồng user khác cùng process sửa
trong handler này. Buffer output được kiểm tra đủ trước khi copy.

Sau syscall, `userret` trong `kernel/trampoline.S` thực hiện `sfence.vma` khi
chuyển sang user page table. Đây là điểm đồng bộ TLB của implementation hiện tại,
giúp lần truy cập sau nhận lại bit A sau khi handler đã xóa. Không kết luận bản
gốc lỗi chỉ vì không có thêm một lệnh fence trùng trong handler. Các test truy
cập lại và gọi lặp đã kiểm chứng hành vi trên QEMU của dự án.

`uvmcopy()` sao chép cả flags của PTE khi fork. Vì vậy, test child xóa snapshot
ban đầu trước khi đo các truy cập mới; không giả định fork tự xóa mọi bit A.

## Kết quả thực tế

`make check-pgaccess`: **7/7 nhóm, 100/100**, từ source riêng của branch.
[Test log và source context](evidence/lab3-pgaccess/context.json):

- `pgtbltest pgaccess` có sẵn.
- Bit 0, bit 31, giới hạn mask 4 byte, truy cập lại cùng trang sau khi xóa A.
- Số trang 0/-1/33/INT_MAX, base lệch trang, MAXVA/tràn địa chỉ, heap end và guard.
- Buffer lỗi không làm mất bit đã quan sát; output hợp lệ không bị đổi khi query lỗi.
- Buffer 4 byte đi qua hai trang writable và kết thúc đúng tại logical heap end.
- Fork cách ly accessed bits; 256 query không làm giảm bộ nhớ rảnh.
- Trace nhận diện syscall 25 bằng tên `pgaccess`.

Đây là bộ test nội bộ theo đề, không phải điểm chấm chính thức của giảng viên.
Tích hợp toàn Lab 3 và minh chứng báo cáo được chốt trên `main` sau merge.

## Nội dung cho báo cáo

PTE_A là dữ liệu theo trang, không phải bộ đếm số lần đọc/ghi hay thời điểm chính
xác của từng truy cập. Bit i của mask đại diện trang `base + i * PGSIZE`.
Sau query thành công, nhóm xóa A để tạo mốc đo mới. Thao tác quét và copy mask
không cần cấp phát heap trong kernel; mask cục bộ có kích thước cố định.

Chính sách input là lựa chọn nhóm trong các điểm đề không quy định chi tiết:
base phải căn trang, 1 <= npages <= 32, vùng quét và output nằm trong logical user
memory, guard bị từ chối. Không cung cấp query cho USYSCALL nằm ngoài `p->sz`.
Test và tài liệu cùng theo chính sách này; không tự coi các lựa chọn khác là sai
nếu giảng viên dùng một giao diện đầu vào rộng hơn.
