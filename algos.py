"""PHASE 3 & 4: Searching, sorting, greedy, DP, backtracking."""


# ---------- PHASE 3 ----------
def linear_search(items, text):                # O(n) - text search on name/restaurant
    text, out = text.lower(), []
    for it in items:
        if text in (it["name"] + " " + it["rest"]).lower():
            out.append(it)
    return out


def binary_search(sorted_items, target, key):  # O(log n) - needs sorted list
    lo, hi = 0, len(sorted_items) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        k = key(sorted_items[mid])
        if k == target:
            i = j = mid                        # collect equal neighbours
            while i > 0 and key(sorted_items[i - 1]) == target:
                i -= 1
            while j < len(sorted_items) - 1 and key(sorted_items[j + 1]) == target:
                j += 1
            return sorted_items[i:j + 1]
        lo, hi = (mid + 1, hi) if k < target else (lo, mid - 1)
    return []


def merge_sort(a, key, rev=False):             # O(n log n)
    if len(a) <= 1:
        return a[:]
    m = len(a) // 2
    L, R = merge_sort(a[:m], key, rev), merge_sort(a[m:], key, rev)
    out, i, j = [], 0, 0
    while i < len(L) and j < len(R):
        take_left = key(L[i]) >= key(R[j]) if rev else key(L[i]) <= key(R[j])
        if take_left:
            out.append(L[i]); i += 1
        else:
            out.append(R[j]); j += 1
    return out + L[i:] + R[j:]


def insertion_sort(a, key):                    # O(n^2) worst, good for small lists
    a = a[:]
    for i in range(1, len(a)):
        cur, j = a[i], i - 1
        while j >= 0 and key(a[j]) > key(cur):
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = cur
    return a


COMPLEXITY = """Linear search   : O(n)        - works on unsorted data
Binary search   : O(log n)    - needs sorted data
Merge sort      : O(n log n)  - used for price / rating
Insertion sort  : O(n^2)      - used for name (small lists)
Greedy          : O(n log n)  - sort by value, pick while it fits
DP knapsack     : O(n * budget)
Backtracking    : O(2^n) worst case (pruned)"""


# ---------- PHASE 4 ----------
def greedy_value(items, budget):               # GREEDY: best rating-per-rupee first
    chosen, spent = [], 0
    for it in merge_sort(items, lambda x: x["rating"] / x["price"], rev=True):
        if spent + it["price"] <= budget:
            chosen.append(it)
            spent += it["price"]
    return chosen


def knapsack(items, budget):                   # DYNAMIC PROGRAMMING: 0/1 knapsack
    n = len(items)
    dp = [[0.0] * (budget + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        p, r = items[i - 1]["price"], items[i - 1]["rating"]
        for w in range(budget + 1):
            dp[i][w] = dp[i - 1][w]
            if p <= w:
                dp[i][w] = max(dp[i][w], dp[i - 1][w - p] + r)
    chosen, w = [], budget
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(items[i - 1])
            w -= items[i - 1]["price"]
    return chosen


def backtrack_exact(items, budget, start=0, cur=None):   # BACKTRACKING: exact-budget combo
    cur = [] if cur is None else cur
    if budget == 0:
        return cur[:]
    for i in range(start, len(items)):
        if items[i]["price"] <= budget:
            cur.append(items[i])
            res = backtrack_exact(items, budget - items[i]["price"], i + 1, cur)
            if res:
                return res
            cur.pop()                          # undo choice
    return None
