from .linked_list import DoublyLinkedList


class HashMap:
    """체이닝 방식으로 해시 충돌을 해결하는 해시맵."""

    def __init__(self, capacity=8):
        self._capacity = capacity
        self._size = 0
        self._load_factor = 0.75

        self._buckets = [
            DoublyLinkedList()
            for _ in range(self._capacity)
        ]

    def _hash(self, key):
        result = 0

        for char in key:
            result = (result * 31 + ord(char)) & 0xFFFFFFFF

        return result % self._capacity

    def put(self, key, value):
        index = self._hash(key)
        bucket = self._buckets[index]

        current = bucket.head

        # 기존 키가 존재하는지 확인
        while current is not None:
            if current.data[0] == key:
                current.data = (key, value)
                return

            current = current.next

        # 새로운 키라면 노드 삽입
        bucket.insert_back((key, value))
        self._size += 1

        # 로드 팩터 확인 - 전체 버킷 개수 대비 저장된 데이터 개수의 비율
        if self._size / self._capacity > self._load_factor:
            self._resize()

    def get(self, key):
        """
        키에 해당하는 값을 반환한다.
        키가 존재하지 않으면 None을 반환한다.

        시간복잡도: 평균 O(1), 최악 O(N)
        (키 길이가 일정하다고 가정)
        """
         
        index = self._hash(key)
        bucket = self._buckets[index]

        current = bucket.head

    # 해당 버킷에서 key를 탐색
        while current is not None:
            if current.data[0] == key:
                return current.data[1]
            current = current.next
        return None

    def remove(self, key):
        index = self._hash(key)
        bucket = self._buckets[index]

        current = bucket.head

        while current is not None:
            if current.data[0] == key:
                # 연결 리스트에서 노드 삭제
                bucket.remove_node(current)
                # 해시맵의 _size 감소
                self._size -= 1
                # True 반환
                return True

            current = current.next

        return False

    def contains(self, key):
        return self.get(key) is not None

    def keys(self):
        result = []

        for bucket in self._buckets:
            current = bucket.head

            while current is not None:
                # result에 key 추가
                result.append(current.data[0])
                # 다음 노드로 이동
                current = current.next

        return result

    def size(self):
        return self._size

    def _resize(self):
        old_buckets = self._buckets

        self._capacity *= 2

        self._buckets = [
            DoublyLinkedList()
            for _ in range(self._capacity)
        ]

        for bucket in old_buckets:
            current = bucket.head

            while current is not None:
                key, value = current.data

                index = self._hash(key)
                self._buckets[index].insert_back((key, value))

                current = current.next