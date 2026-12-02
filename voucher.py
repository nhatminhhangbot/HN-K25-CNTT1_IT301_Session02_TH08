"""Nghiệp vụ kiểm tra mã voucher phát trùng trong một đợt khuyến mãi của Lazada.

Mỗi voucher là một list: [mã voucher, giá trị (nghìn đồng)]. Voucher được phát từ nhiều máy chủ nên một mã có thể bị phát nhiều lần.
"""
import timeit

SAMPLE_VOUCHERS = [
    ["LZ8K2Q1A", 50], ["LZ3M9P0B", 20], ["LZ8K2Q1A", 50], ["LZ7T4R2C", 100],
    ["LZ3M9P0B", 20], ["LZ1X5W6D", 10], ["LZ8K2Q1A", 50],
]
VALUES = (10, 20, 50, 100)


def make_vouchers():
    """Có sẵn. Trả về bản sao lô voucher mẫu."""
    return [v[:] for v in SAMPLE_VOUCHERS]


def make_big_vouchers(n):
    """Có sẵn. Lô giả lập n voucher, khoảng 1% số mã bị phát trùng."""
    return [[f"LZ{(k * 7919) % (n - n // 100):06d}", 10] for k in range(n)]


def issue(vouchers, code_text, value_text):
    """Phát thêm một voucher vào cuối lô (mã trùng vẫn được phát), trả về voucher. Lỗi (lô giữ nguyên):
    "Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ", "Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)"."""
    code = str(code_text).strip().upper()
    if len(code) != 8 or not code.startswith("LZ") or not code.isalnum():
        raise ValueError(
            "Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ")

    if isinstance(value_text, bool):
        raise ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")
    raw_val = str(value_text).strip()
    try:
        value = int(raw_val)
    except ValueError:
        raise ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")

    if value not in VALUES:
        raise ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")

    new_voucher = [code, value]
    vouchers.append(new_voucher)
    return new_voucher


def total_value(vouchers):
    """Tổng giá trị lô (nghìn đồng)."""
    total = 0
    for voucher in vouchers:
        total += voucher[1]
    return total


def find_duplicates_v1(vouchers):
    """Giải pháp 1. List bộ (mã, số lần xuất hiện) của các mã xuất hiện từ 2 lần, xếp tăng dần theo mã;
    không làm đổi vouchers."""
    # Quét từng mã; chỉ đếm lần đầu gặp mã để tránh lặp kết quả và không sửa vouchers
    seen_codes = []
    duplicates = []

    for voucher in vouchers:
        code = voucher[0]
        if code in seen_codes:
            continue
        seen_codes.append(code)

        count = 0
        for item in vouchers:
            if item[0] == code:
                count += 1

        if count >= 2:
            duplicates.append((code, count))

    duplicates.sort(key=lambda pair: pair[0])
    return duplicates


def find_duplicates_v2(vouchers):
    """Giải pháp 2: cùng đầu ra với giải pháp 1, cách làm khác và nhanh hơn rõ rệt khi lô lớn."""
    if not vouchers:
        return []

    # Sắp xếp bản sao danh sách mã theo thứ tự tăng dần O(n log n), rồi đếm liền kề O(n)
    sorted_codes = sorted(voucher[0] for voucher in vouchers)
    duplicates = []

    current_code = sorted_codes[0]
    current_count = 1

    for idx in range(1, len(sorted_codes)):
        code = sorted_codes[idx]
        if code == current_code:
            current_count += 1
        else:
            if current_count >= 2:
                duplicates.append((current_code, current_count))
            current_code = code
            current_count = 1

    if current_count >= 2:
        duplicates.append((current_code, current_count))

    return duplicates


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_vouchers(n): đo bằng timeit một lần mỗi giải pháp (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    results = []
    for n in sizes:
        big_vouchers = make_big_vouchers(n)
        t1_sec = timeit.timeit(
            lambda: find_duplicates_v1(big_vouchers), number=number)
        t2_sec = timeit.timeit(
            lambda: find_duplicates_v2(big_vouchers), number=number)
        results.append((n, t1_sec * 1000.0, t2_sec * 1000.0))
    return results
