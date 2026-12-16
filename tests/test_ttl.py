import time
from mini_redis.server import MiniRedis

redis = MiniRedis()

# 1. 존재하지 않는 키
assert redis.ttl("A") == -2
assert redis.expire("A", 10) == 0

# 2. 만료 시간이 없는 키
redis.set("A", "Apple")
assert redis.ttl("A") == -1

# 3. 정상적인 TTL 설정
assert redis.expire("A", 3) == 1
assert 0 <= redis.ttl("A") <= 3
assert redis.get("A") == "Apple"

# 4. TTL 만료
time.sleep(3.1)

assert redis.get("A") is None
assert redis.ttl("A") == -2
assert redis.exists("A") == 0
assert redis.used_memory == 0
assert redis.lru.size() == 0
assert redis.evicted_keys == 0

# 5. SET 덮어쓰기 시 TTL 초기화
redis.set("B", "Banana")
redis.expire("B", 1)
redis.set("B", "Berry")

assert redis.ttl("B") == -1

time.sleep(1.1)

assert redis.get("B") == "Berry"

# 6. EXPIRE 재설정 (Lazy Deletion 검증)
redis.set("C", "Cherry")
redis.expire("C", 1)
redis.expire("C", 10)

time.sleep(1.1)

assert redis.get("C") == "Cherry"
assert redis.ttl("C") > 0

# 7. 즉시 만료
assert redis.expire("C", 0) == 1
assert redis.get("C") is None
assert redis.ttl("C") == -2

# 8. 삭제 후 동일한 키 재생성
redis.set("D", "Apple")
redis.expire("D", 1)
redis.delete("D")

redis.set("D", "Melon")

time.sleep(1.1)

assert redis.get("D") == "Melon"
assert redis.ttl("D") == -1

# 9. 만료된 데이터의 전체 조회 검사
redis = MiniRedis()
redis.set("A", "Apple")
redis.set("B", "Banana")
redis.expire("A", 1)

time.sleep(1.1)

assert redis.dbsize() == 1
assert redis.keys() == ["B"]
assert redis.used_memory == 7
assert redis.lru.size() == 1
assert redis.evicted_keys == 0

print("All TTL tests passed!")