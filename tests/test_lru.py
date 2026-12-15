from mini_redis.server import MiniRedis

redis = MiniRedis()

redis.set("A", "Apple")
redis.set("B", "Banana")
redis.set("C", "Cherry")

# C <-> B <-> A
assert redis.lru.head.data == "C"
assert redis.lru.tail.data == "A"

# A <-> C <-> B
redis.get("A")
assert redis.lru.head.data == "A"
assert redis.lru.tail.data == "B"

# B <-> A <-> C
redis.set("B", "Berry")
assert redis.lru.head.data == "B"
assert redis.lru.tail.data == "C"
assert redis.lru.size() == 3

# EXISTS는 LRU를 변경하지 않음
redis.exists("C")
assert redis.lru.tail.data == "C"

# 존재하지 않는 키 조회
assert redis.get("X") is None
assert redis.lru.head.data == "B"

# B <-> C
redis.delete("A")
assert redis.lru.head.data == "B"
assert redis.lru.tail.data == "C"
assert redis.lru.size() == 2

# 해시맵과 LRU의 데이터 개수 일치
assert redis.storage.size() == redis.lru.size()

print("All LRU tests passed!")