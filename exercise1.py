# LRU-cache demo for speeding up repeated range-sum queries on a large array.
# Note: To keep the runtime reasonable in this environment, we'll generate "hot" ranges that are relatively narrow,
# which still demonstrate the caching effect under repeated access. The non-hot 5% ranges remain fully random.
import random
import time
from collections import OrderedDict

def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03, max_hot_width=1000):
    hot = []
    for _ in range(hot_pool):
        left = random.randint(0, n-1)
        right = min(n-1, left + random.randint(0, max_hot_width))
        hot.append((left, right))

    queries = []
    for _ in range(q):
        if random.random() < p_update:        # ~3% Update
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:                                 # ~97% Range
            if random.random() < p_hot:       # 95% hot ranges
                left, right = random.choice(hot)
            else:                              # 5% fully random ranges
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)
            queries.append(("Range", left, right))
    return queries

class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.od = OrderedDict()

    def get(self, key):
        if key not in self.od:
            return -1
        value = self.od.pop(key)
        self.od[key] = value
        return value

    def put(self, key, value):
        if key in self.od:
            self.od.pop(key)
        elif len(self.od) >= self.capacity:
            self.od.popitem(last=False)
        self.od[key] = value

    def keys(self):
        return list(self.od.keys())

    def pop(self, key, default=None):
        return self.od.pop(key, default)

def range_sum_no_cache(array, left, right):
    return sum(array[left:right+1])

def update_no_cache(array, index, value):
    array[index] = value

def range_sum_with_cache(array, left, right, cache: LRUCache):
    key = (left, right)
    val = cache.get(key)
    if val != -1:
        return val

    s = sum(array[left:right+1])
    cache.put(key, s)
    return s

def update_with_cache(array, index, value, cache: LRUCache):
    array[index] = value

    for key in cache.keys():
        l, r = key
        if l <= index <= r:
            cache.pop(key, None)

random.seed(42)
N = 100_000
Q = 50_000
K = 1_000

array1 = [random.randint(1, 100) for _ in range(N)]
array2 = list(array1)

queries = make_queries(N, Q, hot_pool=30, p_hot=0.95, p_update=0.03, max_hot_width=1000)

t0 = time.perf_counter()
checksum_no_cache = 0
for qtype, a, b in queries:
    if qtype == "Range":
        checksum_no_cache ^= range_sum_no_cache(array1, a, b)  # XOR to avoid optimizing away
    else:
        update_no_cache(array1, a, b)
t1 = time.perf_counter()
elapsed_no_cache = t1 - t0

cache = LRUCache(capacity=K)
t2 = time.perf_counter()
checksum_with_cache = 0
for qtype, a, b in queries:
    if qtype == "Range":
        checksum_with_cache ^= range_sum_with_cache(array2, a, b, cache)
    else:
        update_with_cache(array2, a, b, cache)
t3 = time.perf_counter()
elapsed_with_cache = t3 - t2

speedup = elapsed_no_cache / elapsed_with_cache if elapsed_with_cache > 0 else float('inf')
print(f"Без кешу : {elapsed_no_cache:8.2f} c")
print(f"LRU-кеш  : {elapsed_with_cache:8.2f} c  (прискорення ×{speedup:.2f})")
print(f"[Для валідації] контрольні значення XOR: no-cache={checksum_no_cache}, cache={checksum_with_cache}")
