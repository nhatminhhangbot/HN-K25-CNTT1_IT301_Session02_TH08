# Phân tích và thiết kế: kiểm tra voucher Lazada

## 1. Input / Output

| Chức năng                      | Dữ liệu nhập (kiểu)                                | Kết quả in ra khi hợp lệ                                                       | Thông báo trong các bẫy                                                                                                                          |
| ------------------------------ | -------------------------------------------------- | ------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1. Xem lô voucher (Toàn bộ)    | Lựa chọn `"1"` (`str`)                             | Danh sách `<stt>. <mã> \| <giá>k` và dòng `Tổng: <n> voucher, giá trị <tổng>k` | Lô rỗng: `Lô voucher đang trống.`                                                                                                                |
| 1. Xem lô voucher (k gần nhất) | Lựa chọn `"2"`, số `k` (`str` -> nguyên dương)     | Tối đa `k` voucher mới nhất (mới nhất trước): `<stt>. <mã> \| <giá>k`          | `k` không nguyên dương: `Lỗi: Số voucher phải là số nguyên dương`<br>Menu phụ sai: `Lựa chọn không hợp lệ.`<br>Lô rỗng: `Lô voucher đang trống.` |
| 2. Phát thêm voucher           | `code_text` (`str`), `value_text` (`str`)          | `Đã phát <MÃ> trị giá <giá>k. Lô có <n> voucher.`                              | Mã sai: `Lỗi: Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ`<br>Giá trị sai: `Lỗi: Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)`   |
| 3. Kiểm tra mã trùng           | Giải pháp `"1"` hoặc `"2"` (`str`)                 | `Mã trùng: <mã1> (<k1> lần), <mã2> (<k2> lần)` hoặc `Không có mã trùng.`       | Menu phụ sai: `Lựa chọn không hợp lệ.`                                                                                                           |
| 4. Đo so sánh hai giải pháp    | Không có input thêm (`SIZES = (1000, 2000, 4000)`) | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)`                               | Không có bẫy input riêng                                                                                                                         |
| 5. Thoát                       | Lựa chọn `"5"` (`str`)                             | `Đã khóa lô voucher. Tạm biệt!`                                                | Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`                                                                            |

## 2. Luồng chương trình

1. Khởi tạo `vouchers = make_vouchers()` (bản sao 7 voucher mẫu).
2. Vào vòng lặp chính:
   - Gọi `show_menu()` và đọc lựa chọn từ người dùng.
   - Nếu chọn `"1"`: gọi `view_menu(vouchers)` để xem toàn bộ (kèm `total_value(vouchers)`) hoặc `k` voucher mới nhất.
   - Nếu chọn `"2"`: đọc mã và giá trị, gọi `issue(vouchers, code_text, value_text)`; bắt `ValueError` nếu dữ liệu sai và giữ nguyên `vouchers`.
   - Nếu chọn `"3"`: gọi `duplicate_menu(vouchers)` để chọn giải pháp 1 hoặc 2, in kết quả mã trùng tăng dần theo mã.
   - Nếu chọn `"4"`: gọi `benchmark_menu()` chạy `benchmark((1000, 2000, 4000))` và in bảng thời gian.
   - Nếu chọn `"5"`: in thông báo khóa lô và thoát vòng lặp.
   - Các lựa chọn khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và lặp lại.

## 3. Hai giải pháp tìm mã trùng

### Giải pháp 1: Quét tuyến tính và đếm từng mã chưa gặp

- **Ý tưởng**: Duyệt qua từng voucher trong danh sách; nếu mã chưa có trong danh sách `seen_codes`, đếm số lần xuất hiện của mã đó trên toàn bộ lô. Nếu số lần >= 2, ghi nhận `(mã, số_lần)` rồi sắp xếp kết quả theo mã tăng dần.
- **Minh họa trên lô mẫu** (`LZ8K2Q1A`, `LZ3M9P0B`, `LZ8K2Q1A`, `LZ7T4R2C`, `LZ3M9P0B`, `LZ1X5W6D`, `LZ8K2Q1A`):
  - Gặp `LZ8K2Q1A` (chưa gặp) -> đếm toàn lô được `3` lần -> lưu `("LZ8K2Q1A", 3)`.
  - Gặp `LZ3M9P0B` (chưa gặp) -> đếm toàn lô được `2` lần -> lưu `("LZ3M9P0B", 2)`.
  - Gặp `LZ8K2Q1A` (đã có trong `seen_codes`) -> bỏ qua.
  - Gặp `LZ7T4R2C` -> đếm được `1` lần -> không lấy.
  - Sắp xếp tăng dần theo mã -> `[("LZ3M9P0B", 2), ("LZ8K2Q1A", 3)]`.
- **Mã giả**:

      seen = [], result = []
        for v in vouchers:
            if v.code not in seen:
                seen.append(v.code)
                cnt = count v.code in vouchers
                if cnt >= 2:
                    result.append((v.code, cnt))
        sort result by code ascending
        return result

### Giải pháp 2: Sắp xếp danh sách mã rồi đếm cụm liền kề

- **Ý tưởng**: Trích xuất danh sách mã voucher thành một danh sách mới và sắp xếp tăng dần bằng `sorted()` (độ phức tạp `O(n log n)`). Sau khi sắp xếp, các mã giống nhau sẽ đứng liền kề nhau nên chỉ cần duyệt qua một lượt `O(n)` để đếm độ dài từng cụm và lấy các mã có số lần xuất hiện >= 2. Danh sách kết quả đã tự động tăng dần theo mã và không làm thay đổi `vouchers` gốc.
- **Minh họa trên lô mẫu**:
  - Danh sách mã sau khi sắp xếp: `["LZ1X5W6D", "LZ3M9P0B", "LZ3M9P0B", "LZ7T4R2C", "LZ8K2Q1A", "LZ8K2Q1A", "LZ8K2Q1A"]`.
  - Cụm `"LZ1X5W6D"`: xuất hiện `1` lần -> bỏ qua.
  - Cụm `"LZ3M9P0B"`: xuất hiện `2` lần -> ghi nhận `("LZ3M9P0B", 2)`.
  - Cụm `"LZ7T4R2C"`: xuất hiện `1` lần -> bỏ qua.
  - Cụm `"LZ8K2Q1A"`: xuất hiện `3` lần -> ghi nhận `("LZ8K2Q1A", 3)`.
  - Kết quả trả về: `[("LZ3M9P0B", 2), ("LZ8K2Q1A", 3)]`.
- **Mã giả**:

      nếu vouchers rỗng:
            trả về []
        sorted_codes = sắp xếp tăng dần danh sách mã của vouchers
        duplicates = []
        current_code = sorted_codes[0]
        current_count = 1
        với i chạy từ 1 đến len(sorted_codes) - 1:
            nếu sorted_codes[i] == current_code:
                current_count += 1
            ngược lại:
                nếu current_count >= 2:
                    thêm (current_code, current_count) vào duplicates
                current_code = sorted_codes[i]
                current_count = 1
        nếu current_count >= 2:
            thêm (current_code, current_count) vào duplicates
        trả về duplicates

## 4. So sánh

| Tiêu chí              | Giải pháp 1                                                          | Giải pháp 2                                                                 |
| --------------------- | -------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| Tốc độ (Big-O, số đo) | `O(n^2)`; thời gian tăng khoảng `4x` khi `n` gấp đôi                 | `O(n log n)` (sắp xếp + duyệt 1 lần); tăng chậm hơn nhiều khi `n` lớn       |
| Bộ nhớ phụ            | `O(u)` với `u` là số mã duy nhất (`seen_codes`, `duplicates`)        | `O(n)` cho danh sách mã đã sắp xếp (`sorted_codes`) và kết quả              |
| Độ dễ đọc             | Cao, trực quan, đúng tư duy đếm từng mã trên lô                      | Khá cao, rõ ràng theo hai bước sắp xếp và đếm cụm liền kề                   |
| Dễ bảo trì            | Dễ hiểu nhưng chậm khi dữ liệu lớn, dễ thành điểm nghẽn hiệu năng    | Gọn, tách biệt bước sắp xếp và đếm, dễ tối ưu và bảo trì                    |
| Phù hợp lô 200.000 mã | Không phù hợp vì số phép so sánh tăng theo bình phương kích thước lô | Phù hợp, xử lý nhanh dưới 2 giây mà không dùng `dict`, `set`, `collections` |

Phiên bản Python, máy đo: Python 3.14, Windows 10

| n     | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
| ----- | ---------------- | ---------------- |
| 1.000 | 64.26            | 0.19             |
| 2.000 | 241.33           | 0.49             |
| 4.000 | 932.69           | 0.69             |

Lựa chọn và lý do: Chọn **Giải pháp 2** cho lô `200.000` mã vì độ phức tạp `O(n log n)` giúp tìm mã trùng nhanh hơn hẳn so với `O(n^2)` của Giải pháp 1, đáp ứng yêu cầu chạy trong vòng `2` giây trước giờ mở bán, giữ nguyên danh sách đầu vào và không dùng cấu trúc bảng băm/tập hợp (`dict`, `set`, `collections`).
