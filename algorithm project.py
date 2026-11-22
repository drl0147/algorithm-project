def new_stats():
    return {"comparisons": 0, "swaps": 0, "writes": 0, "peak_aux": 0}


def bubble_sort(arr, stats):
    n = len(arr)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            stats["comparisons"] += 1
            yield ("compare", j, j + 1)
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                stats["swaps"] += 1
                swapped = True
                yield ("swap", j, j + 1)
        yield ("sorted", n - 1 - i)
        if not swapped:
            break


def selection_sort(arr, stats):
    n = len(arr)
    for i in range(n - 1):
        min_idx = i
        for j in range(i + 1, n):
            stats["comparisons"] += 1
            yield ("compare", min_idx, j)
            if arr[j] < arr[min_idx]:
                min_idx = j
        if min_idx != i:
            arr[i], arr[min_idx] = arr[min_idx], arr[i]
            stats["swaps"] += 1
            yield ("swap", i, min_idx)
        yield ("sorted", i)


def insertion_sort(arr, stats):
    for i in range(1, len(arr)):
        j = i
        while j > 0:
            stats["comparisons"] += 1
            yield ("compare", j - 1, j)
            if arr[j - 1] <= arr[j]:
                break
            arr[j - 1], arr[j] = arr[j], arr[j - 1]
            stats["swaps"] += 1
            yield ("swap", j - 1, j)
            j -= 1


def merge_sort(arr, stats):
    yield from merge_sort_range(arr, 0, len(arr) - 1, stats)


def merge_sort_range(arr, lo, hi, stats):
    if lo >= hi:
        return
    mid = (lo + hi) // 2
    yield from merge_sort_range(arr, lo, mid, stats)
    yield from merge_sort_range(arr, mid + 1, hi, stats)

    left = arr[lo:mid + 1]
    right = arr[mid + 1:hi + 1]
    stats["peak_aux"] = max(stats["peak_aux"], len(left) + len(right))

    i = j = 0
    k = lo
    while i < len(left) and j < len(right):
        stats["comparisons"] += 1
        yield ("compare", lo + i, mid + 1 + j)
        if left[i] <= right[j]:
            arr[k] = left[i]
            i += 1
        else:
            arr[k] = right[j]
            j += 1
        stats["writes"] += 1
        yield ("write", k, arr[k])
        k += 1

    while i < len(left):
        arr[k] = left[i]
        i += 1
        stats["writes"] += 1
        yield ("write", k, arr[k])
        k += 1

    while j < len(right):
        arr[k] = right[j]
        j += 1
        stats["writes"] += 1
        yield ("write", k, arr[k])
        k += 1


def quick_sort(arr, stats):
    stack = [(0, len(arr) - 1)]
    while stack:
        stats["peak_aux"] = max(stats["peak_aux"], 2 * len(stack))
        lo, hi = stack.pop()
        if lo > hi:
            continue
        if lo == hi:
            yield ("sorted", lo)
            continue

        pivot = arr[hi]
        i = lo
        for j in range(lo, hi):
            stats["comparisons"] += 1
            yield ("compare", j, hi)
            if arr[j] <= pivot:
                if i != j:
                    arr[i], arr[j] = arr[j], arr[i]
                    stats["swaps"] += 1
                    yield ("swap", i, j)
                i += 1
        if i != hi:
            arr[i], arr[hi] = arr[hi], arr[i]
            stats["swaps"] += 1
            yield ("swap", i, hi)
        yield ("sorted", i)

        if i - lo > hi - i:
            stack.append((lo, i - 1))
            stack.append((i + 1, hi))
        else:
            stack.append((i + 1, hi))
            stack.append((lo, i - 1))


ALGORITHMS = {
    "Bubble Sort": bubble_sort,
    "Selection Sort": selection_sort,
    "Insertion Sort": insertion_sort,
    "Merge Sort": merge_sort,
    "Quick Sort": quick_sort,
}


def run_to_end(name, data):
    # Runs a sort with no visualization; returns the sorted copy and its stats
    arr = list(data)
    stats = new_stats()
    for _ in ALGORITHMS[name](arr, stats):
        pass
    return arr, stats