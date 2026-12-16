from mini_redis.server import MiniRedis

redis = MiniRedis()

# 초기 상태
assert redis.used_memory == 0
assert redis.maxmemory == 0
assert redis.evicted_keys == 0

# 메모리 사용량 확인
redis.set("A", "Apple")
redis.set("B", "Banana")

assert redis.used_memory == 13

# 기존 데이터 덮어쓰기
redis.set("A", "Hi")
assert redis.used_memory == 10
assert redis.dbsize() == 2

# 데이터 삭제
redis.delete("A")
assert redis.used_memory == 7
assert redis.evicted_keys == 0

# UTF-8 바이트 계산
redis.set("C", "사과")
assert redis.used_memory == 14

# LRU 자동 제거 테스트
redis = MiniRedis()
redis.config_set_maxmemory(20)

redis.set("A", "Apple")    # 6 bytes
redis.set("B", "Banana")   # 7 bytes
redis.set("C", "Cherry")   # 7 bytes

assert redis.used_memory == 20

# A를 최근 사용 데이터로 변경
redis.get("A")

# B가 가장 오래된 데이터
redis.set("D", "Melon")    # 6 bytes

assert redis.get("B") is None
assert redis.used_memory == 19
assert redis.evicted_keys == 1

# OOM 테스트
result = redis.set("X", "a" * 30)

assert result.startswith("(error) OOM")
assert redis.exists("X") == 0
assert redis.used_memory == 19
assert redis.evicted_keys == 1

# 메모리 제한 감소
redis.config_set_maxmemory(6)

assert redis.used_memory == 6
assert redis.dbsize() == 1
assert redis.exists("D") == 1
assert redis.evicted_keys == 3

# 무제한 설정
redis.config_set_maxmemory(0)
redis.set("Z", "a" * 100)

assert redis.used_memory == 107

# 메모리 상태 출력
print(redis.info_memory())

print("All Memory tests passed!")