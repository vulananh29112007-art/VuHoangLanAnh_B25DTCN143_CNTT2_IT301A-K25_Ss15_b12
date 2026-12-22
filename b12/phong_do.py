"""Công cụ đo số phép so sánh của ba thuật toán sắp xếp cho nhóm hạ tầng Lazada."""
import random

KINDS = ["xáo trộn", "gần xếp xong", "đã xếp", "xếp ngược"]
NAMES = {"selection": "Selection", "bubble": "Bubble", "insertion": "Insertion"}


def _sort_ascending(values):
    """Sắp xếp tăng dần bản chép của values bằng Insertion sort (không dùng sort/sorted)."""
    result = list(values)
    for i in range(1, len(result)):
        key = result[i]
        j = i - 1
        while j >= 0 and result[j] > key:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = key
    return result


def make_data(kind, n, seed=15):
    """List n giá thuộc loại kind, luôn giống nhau với cùng (kind, n, seed); loại sai thì ValueError."""
    if kind not in KINDS:
        raise ValueError(f"Loại dữ liệu không hợp lệ: {kind}")

    base = random.Random(seed).sample(range(max(1000, 10 * n)), n)
    if kind == "xáo trộn":
        return base

    ordered = _sort_ascending(base)
    if kind == "đã xếp":
        return ordered
    if kind == "xếp ngược":
        return ordered[::-1]

    # Loại "gần xếp xong": đổi chỗ 5 cặp kề nhau bằng bộ sinh số ngẫu nhiên riêng.
    if n >= 2:
        rng = random.Random(seed + 1)
        for _ in range(5):
            k = rng.randrange(n - 1)
            ordered[k], ordered[k + 1] = ordered[k + 1], ordered[k]
    return ordered


def _selection_count(arr):
    comparisons = 0
    n = len(arr)
    for i in range(n - 1):
        min_index = i
        for j in range(i + 1, n):
            comparisons += 1
            if arr[j] < arr[min_index]:
                min_index = j
        arr[i], arr[min_index] = arr[min_index], arr[i]
    return comparisons


def _bubble_count(arr):
    comparisons = 0
    n = len(arr)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            comparisons += 1
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break
    return comparisons


def _insertion_count(arr):
    comparisons = 0
    n = len(arr)
    for i in range(1, n):
        key = arr[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if arr[j] > key:
                arr[j + 1] = arr[j]
                j -= 1
            else:
                break
        arr[j + 1] = key
    return comparisons


def count(algorithm, data):
    """Số phép so sánh hai phần tử khi xếp một BẢN CHÉP của data; tên sai thì ValueError."""
    if algorithm not in NAMES:
        raise ValueError(f"Thuật toán không hợp lệ: {algorithm}")
    if len(data) < 2:
        return 0

    arr = list(data)
    if algorithm == "selection":
        return _selection_count(arr)
    if algorithm == "bubble":
        return _bubble_count(arr)
    return _insertion_count(arr)


def growth(algorithm, kind, n):
    """Dòng "4950 -> 19900 (×4.02)": số đếm với n và 2n; n < 2 thì "Không đủ dữ liệu"."""
    if n < 2:
        return "Không đủ dữ liệu"
    c1 = count(algorithm, make_data(kind, n))
    c2 = count(algorithm, make_data(kind, 2 * n))
    return f"{c1} -> {c2} (×{c2 / c1:.2f})"


def recommend(n):
    """Mỗi loại dữ liệu một dòng: loại, ba số đếm, thuật toán nên dùng."""
    lines = []
    algs = list(NAMES.keys())
    for kind in KINDS:
        data = make_data(kind, n)
        counts = [count(alg, data) for alg in algs]
        min_count = min(counts)
        winners = [NAMES[alg] for alg, c in zip(algs, counts) if c == min_count]
        verdict = "như nhau" if len(winners) == len(algs) else " hoặc ".join(winners)
        lines.append(f"{kind}: {counts[0]} / {counts[1]} / {counts[2]} -> {verdict}")
    return lines


if __name__ == "__main__":
    print("\n".join(recommend(100)))
    print("Insertion, gần xếp xong:", growth("insertion", "gần xếp xong", 100))
    print("Selection, đã xếp:", growth("selection", "đã xếp", 100))
    print("n = 1:", growth("bubble", "xáo trộn", 1))
    data = make_data("xáo trộn", 5)
    print(data, count("bubble", data), data)
    for bad in (("heap", data), ("insertion", None)):
        try:
            print(count(*bad) if bad[1] is not None else make_data("ngẫu nhiên", 5))
        except ValueError as error:
            print(error)
