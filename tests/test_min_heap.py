from mini_redis.structures.min_heap import MinHeap

heap = MinHeap()

# 빈 힙 테스트
assert heap.size() == 0
assert heap.peek() is None
assert heap.pop() is None

# 데이터 삽입 테스트
for value in [10, 5, 8, 3, 12, 2]:
    heap.push(value)

assert heap.size() == 6
assert heap.peek() == 2

# 작은 값부터 순서대로 삭제되는지 확인
for value in [2, 3, 5, 8, 10, 12]:
    assert heap.pop() == value

assert heap.size() == 0

# 중복 데이터 테스트
for value in [5, 3, 3, 1]:
    heap.push(value)

for value in [1, 3, 3, 5]:
    assert heap.pop() == value

# 왼쪽 자식만 존재하는 경우
for value in [1, 2, 3]:
    heap.push(value)

assert heap.pop() == 1
assert heap.peek() == 2
assert heap.pop() == 2
assert heap.pop() == 3

# TTL을 위한 튜플 테스트
heap.push((30, "user:1"))
heap.push((10, "user:2"))
heap.push((20, "user:3"))

assert heap.peek() == (10, "user:2")
assert heap.pop() == (10, "user:2")
assert heap.pop() == (20, "user:3")
assert heap.pop() == (30, "user:1")

assert heap.size() == 0

print("All MinHeap tests passed!")