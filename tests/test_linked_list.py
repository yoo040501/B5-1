from mini_redis.structures.linked_list import DoublyLinkedList

lst = DoublyLinkedList()

# 빈 리스트 확인
assert lst.size() == 0
assert lst.remove_front() is None
assert lst.remove_back() is None

# 삽입 테스트
a = lst.insert_back("A")
b = lst.insert_back("B")
c = lst.insert_back("C")
d = lst.insert_front("D")

# D <-> A <-> B <-> C
assert lst.head is d
assert lst.tail is c
assert lst.size() == 4
assert d.next is a
assert a.prev is d

# 중간 노드 삭제
lst.remove_node(b)

# D <-> A <-> C
assert a.next is c
assert c.prev is a
assert lst.size() == 3

# 마지막 노드를 맨 앞으로 이동
lst.move_to_front(c)

# C <-> D <-> A
assert lst.head is c
assert lst.tail is a
assert c.prev is None
assert c.next is d
assert d.prev is c
assert lst.size() == 3

# 맨 앞 삭제
assert lst.remove_front() is c
assert lst.head is d
assert d.prev is None

# 맨 뒤 삭제
assert lst.remove_back() is a
assert lst.tail is d
assert d.next is None

# 마지막 남은 노드 삭제
lst.remove_node(d)

assert lst.head is None
assert lst.tail is None
assert lst.size() == 0

print("All tests passed!")