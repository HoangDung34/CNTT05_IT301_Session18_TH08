"""Hàng chờ xử lý yêu cầu hoàn hàng của Lazada: hai giải pháp xếp ưu tiên nhiều tiêu chí, đổi giải pháp, đo so sánh."""
import random
import timeit


def make_queue():
    """Có sẵn. Dữ liệu mẫu: list (mã, khách VIP, số ngày chờ, giá trị đơn nghìn đồng) theo thứ tự gửi yêu cầu."""
    return [("RT1001", False, 5, 450), ("RT1002", True, 2, 1200), ("RT1003", False, 5, 980),
            ("RT1004", True, 2, 1200), ("RT1005", False, 7, 150), ("RT1006", True, 4, 300)]


def comes_first(x, y):
    """True nếu yêu cầu x đứng trước hoặc ngang y: VIP trước, chờ lâu trước, giá trị lớn trước, mã nhỏ trước.

    So từng tiêu chí bằng if, không dựng tuple khóa.
    """
    if x[1] != y[1]:
        return x[1] and not y[1]
    if x[2] != y[2]:
        return x[2] > y[2]
    if x[3] != y[3]:
        return x[3] > y[3]
    return x[0] <= y[0]


def rank_v1(queue):
    """Giải pháp 1: Merge sort tự viết dùng comes_first; trả list MỚI theo thứ tự ưu tiên, không sửa queue."""
    n = len(queue)
    if n <= 1:
        return list(queue)
    mid = n // 2
    left = rank_v1(queue[:mid])
    right = rank_v1(queue[mid:])
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if comes_first(left[i], right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    if i < len(left):
        merged.extend(left[i:])
    if j < len(right):
        merged.extend(right[j:])
    return merged


def rank_v2(queue):
    """Giải pháp 2: cùng kết quả với rank_v1 bằng một lần sorted với khóa tuple (không dùng reverse)."""
    return sorted(queue, key=lambda r: (not r[1], -r[2], -r[3], r[0]))


def choose(which):
    """Trả hàm xếp của giải pháp which ("1" hoặc "2")."""
    choice = str(which).strip()
    if choice == "1":
        return rank_v1
    if choice == "2":
        return rank_v2
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def add_request(queue, code, vip_text, days_text, value_text):
    """Thêm yêu cầu vào cuối; trả mã. Kiểm tra theo thứ tự: mã (RT và 4 chữ số), trùng mã, VIP (c/k), số ngày (0-60), giá trị (1-100000)."""
    req_code = str(code).strip().upper()
    if len(req_code) != 6 or not req_code.startswith("RT") or not req_code[2:].isdigit():
        raise ValueError("Mã yêu cầu phải có dạng RT và 4 chữ số")
    if any(r[0] == req_code for r in queue):
        raise ValueError(f"Mã yêu cầu đã có: {req_code}")
    vip_clean = str(vip_text).strip().lower()
    if vip_clean not in ("c", "k"):
        raise ValueError("Khách VIP phải nhập c hoặc k")
    is_vip = vip_clean == "c"
    try:
        days = int(str(days_text).strip())
    except ValueError:
        raise ValueError("Số ngày chờ phải từ 0 đến 60")
    if not (0 <= days <= 60):
        raise ValueError("Số ngày chờ phải từ 0 đến 60")
    try:
        value = int(str(value_text).strip())
    except ValueError:
        raise ValueError("Giá trị đơn phải từ 1 đến 100000 (nghìn đồng)")
    if not (1 <= value <= 100000):
        raise ValueError("Giá trị đơn phải từ 1 đến 100000 (nghìn đồng)")
    queue.append((req_code, is_vip, days, value))
    return req_code


def process(queue, k_text, rank):
    """Xử lý k yêu cầu đầu theo thứ tự ưu tiên (rank là rank_v1 hoặc rank_v2): xóa khỏi queue, trả list đã xử lý.

    Các yêu cầu còn lại giữ thứ tự gửi.
    """
    n = len(queue)
    if n == 0:
        raise ValueError("Không còn yêu cầu nào")
    try:
        k = int(str(k_text).strip())
    except ValueError:
        raise ValueError(f"Số yêu cầu phải từ 1 đến {n}")
    if not (1 <= k <= n):
        raise ValueError(f"Số yêu cầu phải từ 1 đến {n}")
    ordered = rank(queue)
    done = ordered[:k]
    done_codes = {r[0] for r in done}
    queue[:] = [r for r in queue if r[0] not in done_codes]
    return done


def make_fake_queue(rng, count):
    """Có sẵn. Hàng chờ giả count yêu cầu."""
    return [("RT%06d" % k, rng.random() < 0.2, rng.randint(0, 30), rng.randint(1, 50) * 50) for k in range(count)]


def benchmark(sizes=(5000, 10000, 20000)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2): xếp hàng chờ giả n yêu cầu (hạt giống 8)."""
    results = []
    for n in sizes:
        rng = random.Random(8)
        sample = make_fake_queue(rng, n)
        t1 = timeit.timeit(lambda: rank_v1(sample), number=1) * 1000
        t2 = timeit.timeit(lambda: rank_v2(sample), number=1) * 1000
        results.append((n, t1, t2))
    return results