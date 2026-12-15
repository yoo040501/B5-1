from mini_redis.server import MiniRedis

redis = MiniRedis()

# 초기 상태
assert redis.dbsize() == 0
assert redis.get("A") is None
assert redis.exists("A") == 0
assert redis.keys() == []

# 데이터 저장
assert redis.set("A", "Apple") == "OK"
assert redis.set("B", "Banana") == "OK"

# 데이터 조회
assert redis.get("A") == "Apple"
assert redis.get("B") == "Banana"

# 기존 데이터 덮어쓰기
redis.set("A", "Avocado")
assert redis.get("A") == "Avocado"
assert redis.dbsize() == 2

# 키 존재 여부
assert redis.exists("A") == 1
assert redis.exists("C") == 0

# 전체 키 조회
assert sorted(redis.keys()) == ["A", "B"]

# 데이터 삭제
assert redis.delete("A") == 1
assert redis.delete("A") == 0
assert redis.get("A") is None
assert redis.dbsize() == 1

print("All MiniRedis basic tests passed!")