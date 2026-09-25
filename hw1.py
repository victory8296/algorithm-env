import random
import sys
import time

# 재귀 깊이 제한 확장 (Quick Sort 최악 케이스 대비)
sys.setrecursionlimit(200000)

# ==================================================
# 1. Quick Sort (Median-of-Three 적용 피벗 최적화 버전)
# ==================================================
def quick_sort(arr):
    def _quick_sort(items, low, high):
        if low < high:
            pivot_idx = partition(items, low, high)
            _quick_sort(items, low, pivot_idx - 1)
            _quick_sort(items, pivot_idx + 1, high)

    def partition(items, low, high):
        # Median-of-Three 피벗 선택
        mid = (low + high) // 2
        if items[low] > items[mid]:
            items[low], items[mid] = items[mid], items[low]
        if items[low] > items[high]:
            items[low], items[high] = items[high], items[low]
        if items[mid] > items[high]:
            items[mid], items[high] = items[high], items[mid]

        items[mid], items[high] = items[high], items[mid]
        pivot = items[high]

        i = low - 1
        for j in range(low, high):
            if items[j] <= pivot:
                i += 1
                items[i], items[j] = items[j], items[i]
        items[i + 1], items[high] = items[high], items[i + 1]
        return i + 1

    arr_copy = arr.copy()
    _quick_sort(arr_copy, 0, len(arr_copy) - 1)
    return arr_copy

# ==================================================
# 2. Counting Sort
# ==================================================
def counting_sort(arr):
    if not arr:
        return []

    min_val = min(arr)
    max_val = max(arr)
    K = max_val - min_val + 1

    count = [0] * K
    output = [0] * len(arr)

    for num in arr:
        count[num - min_val] += 1

    for i in range(1, K):
        count[i] += count[i - 1]

    for num in reversed(arr):
        output[count[num - min_val] - 1] = num
        count[num - min_val] -= 1

    return output

# ==================================================
# 3. Timsort (Python 내장 sorted / C-API 최적화 팀정렬 함수)
# ==================================================
def tim_sort(arr):
    # Python의 sorted() 및 list.sort()는 C언어로 구현된 Timsort임
    return sorted(arr)

# ==================================================
# Benchmarking Framework
# ==================================================
def run_benchmark():
    sizes = [1000, 10000, 100000]
    data_types = ['Random', 'Sorted', 'Reversed', 'Duplicates']

    print(f"{'Algorithm':<15} | {'Size':<8} | {'Type':<10} | {'Time (ms)':<10}")
    print("-" * 52)

    for size in sizes:
        for d_type in data_types:
            if d_type == 'Random':
                data = [random.randint(0, 100000) for _ in range(size)]
            elif d_type == 'Sorted':
                data = list(range(size))
            elif d_type == 'Reversed':
                data = list(range(size, 0, -1))
            elif d_type == 'Duplicates':
                data = [random.randint(0, 10) for _ in range(size)]

            # Quick Sort
            try:
                start = time.perf_counter()
                quick_sort(data)
                q_time = (time.perf_counter() - start) * 1000
                print(f"{'Quick Sort':<15} | {size:<8} | {d_type:<10} | {q_time:<10.2f}")
            except RecursionError:
                print(f"{'Quick Sort':<15} | {size:<8} | {d_type:<10} | {'RecursionErr':<10}")

            # Counting Sort
            start = time.perf_counter()
            counting_sort(data)
            c_time = (time.perf_counter() - start) * 1000
            print(f"{'Counting Sort':<15} | {size:<8} | {d_type:<10} | {c_time:<10.2f}")

            # Timsort
            start = time.perf_counter()
            tim_sort(data)
            t_time = (time.perf_counter() - start) * 1000
            print(f"{'Timsort':<15} | {size:<8} | {d_type:<10} | {t_time:<10.2f}")
            print("-" * 52)

if __name__ == "__main__":
    run_benchmark()
