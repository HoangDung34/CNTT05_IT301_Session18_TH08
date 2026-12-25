# Phân tích và thiết kế: hàng chờ hoàn hàng Lazada

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng chờ | Chọn `1` (str) | Danh sách yêu cầu theo thứ tự ưu tiên (không sửa hàng chờ gốc) | Hàng chờ trống: `Không còn yêu cầu nào` |
| 2. Thêm yêu cầu | Mã (str), VIP `c`/`k` (str), số ngày 0–60 (int), giá trị 1–100000 (int) | `Đã thêm <mã>` | Sai mã: `Lỗi: Mã yêu cầu phải có dạng RT và 4 chữ số`; Trùng mã: `Lỗi: Mã yêu cầu đã có: <mã>`; Sai VIP: `Lỗi: Khách VIP phải nhập c hoặc k`; Sai ngày: `Lỗi: Số ngày chờ phải từ 0 đến 60`; Sai giá trị: `Lỗi: Giá trị đơn phải từ 1 đến 100000 (nghìn đồng)` |
| 3. Xử lý k yêu cầu | `k` (int, `1..n`) | `Đã xử lý:`, danh sách `k` yêu cầu đã lấy, `Còn <n> yêu cầu` (phần còn lại giữ thứ tự gửi) | Hàng chờ trống: `Lỗi: Không còn yêu cầu nào`; Sai `k`: `Lỗi: Số yêu cầu phải từ 1 đến <n>` |
| 4. Chọn giải pháp | `1` hoặc `2` (str) | `Đang dùng giải pháp <1|2>` | Sai lựa chọn: `Lỗi: Giải pháp phải là 1 hoặc 2` |
| 5. Đo so sánh | Chọn `5` (str) | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` với `n = 5000, 10000, 20000` | Không dừng nếu `rank_v1` chạy lâu |
| 6. Thoát | Chọn `6` (str) | `Tạm biệt!` và kết thúc chương trình | Menu khác `1–6`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

1. Khởi tạo `queue = make_queue()`, mặc định giải pháp `1` (`rank_v1`).
2. Lặp vô hạn: in menu -> nhận lựa chọn -> gọi hàm nghiệp vụ tương ứng (trong `try...except ValueError`).
3. Nếu có `ValueError`, in `Lỗi: <thông báo>` và quay lại menu.
4. Nếu chọn `6`, in `Tạm biệt!` và `break`.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

- Giải pháp 1: Chia đôi đệ quy, trộn hai mảng con bằng hàm `comes_first(x, y)`. So sánh lần lượt bằng `if`: VIP trước (`x[1]` là `True`), chờ lâu hơn (`x[2] > y[2]`), giá trị lớn hơn (`x[3] > y[3]`), mã nhỏ hơn (`x[0] <= y[0]`). Dùng `<=` ở tiêu chí cuối giữ tính ổn định.
- Giải pháp 2: Dùng `sorted(queue, key=lambda r: (not r[1], -r[2], -r[3], r[0]))`. Không dùng `reverse=True` vì sẽ đảo cả mã yêu cầu. Trong Python `False < True`, nên `not r[1]` biến VIP (`True`) thành `False` (0) và thường (`False`) thành `True` (1), giúp xếp VIP lên trước.

Thứ tự 6 yêu cầu mẫu (giống nhau ở cả 2 giải pháp):

1. RT1006 | VIP    | chờ 4 ngày | 300k
2. RT1002 | VIP    | chờ 2 ngày | 1200k   (bằng nhau 3 tiêu chí, RT1002 < RT1004)
3. RT1004 | VIP    | chờ 2 ngày | 1200k
4. RT1005 | thường | chờ 7 ngày | 150k
5. RT1003 | thường | chờ 5 ngày | 980k
6. RT1001 | thường | chờ 5 ngày | 450k
```

Mã giả:
Hàm comes_first(x, y):
    nếu x.vip != y.vip: trả về (x.vip là True và y.vip là False)
    nếu x.ngay != y.ngay: trả về x.ngay > y.ngay
    nếu x.gia_tri != y.gia_tri: trả về x.gia_tri > y.gia_tri
    trả về x.ma <= y.ma

Hàm rank_v1(queue):
    nếu len(queue) <= 1: trả về bản sao queue
    chia đôi left, right -> đệ quy rank_v1
    trộn left và right theo comes_first -> trả về mảng mới

Hàm rank_v2(queue):
    trả về sorted(queue, key = (not r.vip, -r.ngay, -r.gia_tri, r.ma))
```

## 4. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | Chậm hơn (nhiều vòng lặp Python, đệ quy) | Nhanh hơn nhiều (~5–6 lần) dù cùng O(n log n) |
| Bộ nhớ | O(n) (tạo nhiều mảng con khi cắt lát đệ quy) | O(n) (cấp phát mảng khóa và Timsort tối ưu) |
| Độ dễ đọc | Dài hơn, cần đọc cả hàm `rank_v1` và `comes_first` | Ngắn gọn (1 dòng), trực quan với người biết Python |
| Dễ bảo trì khi thêm luật | Dễ hơn khi luật phức tạp, không phụ thuộc kiểu số | Rất dễ nếu tiêu chí so sánh được bằng tuple |
| Phù hợp bối cảnh | Hợp để học bản chất thuật toán / luật so sánh tùy biến | Hợp cho ứng dụng thực tế cần tốc độ và code gọn |

Phiên bản Python, máy đo: python 3.14, window 11

## 5. Lựa chọn

Chọn giải pháp 2 vì nhanh hơn rõ rệt khi dữ liệu lớn (n = 20.000), code ngắn gọn, dễ đọc, tận dụng tối đa hàm chuẩn của Python và đáp ứng đúng toàn bộ yêu cầu ưu tiên hiện tại.