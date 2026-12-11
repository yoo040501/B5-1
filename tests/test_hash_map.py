from mini_redis.structures.hash_map import HashMap

hm = HashMap()

# 초기 상태
assert hm.size() == 0
assert hm.get("A") is None
assert hm.remove("A") is False
assert hm.keys() == []

# 데이터 저장
hm.put("A", 10)
assert hm.get("A") == 10
assert hm.size() == 1

# 해시 충돌 테스트
hm.put("I", 20)
hm.put("Q", 30)

assert hm._hash("A") == hm._hash("I")
assert hm._hash("I") == hm._hash("Q")

assert hm.get("A") == 10
assert hm.get("I") == 20
assert hm.get("Q") == 30
assert hm.size() == 3

# 기존 데이터 덮어쓰기
hm.put("A", 100)
assert hm.get("A") == 100
assert hm.size() == 3

# 키 존재 여부
assert hm.contains("A") is True
assert hm.contains("Z") is False

# 충돌한 데이터 중 중간 노드 삭제
assert hm.remove("I") is True
assert hm.get("I") is None
assert hm.get("A") == 100
assert hm.get("Q") == 30
assert hm.size() == 2

# 전체 키 확인
assert sorted(hm.keys()) == ["A", "Q"]

# 버킷 확장 테스트
for i in range(4):
    hm.put(f"key{i}", i)

assert hm.size() == 6
assert hm._capacity == 8

# 7번째 데이터 삽입
hm.put("key4", 4)

assert hm.size() == 7
assert hm._capacity == 16

# 확장 이후 기존 데이터 유지 확인
assert hm.get("A") == 100
assert hm.get("Q") == 30

for i in range(5):
    assert hm.get(f"key{i}") == i

# 전체 데이터 삭제
for key in hm.keys():
    assert hm.remove(key) is True

assert hm.size() == 0
assert hm.keys() == []

print("All HashMap tests passed!")