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
        """문자열의 32비트 해시값을 계산하고 현재 버킷 개수로 나눈 나머지를 반환한다."""
        result = 0

        for char in key:
            # 문자 순서를 반영해 누적하고 하위 32비트만 남긴다.
            result = (result * 31 + ord(char)) & 0xFFFFFFFF

        return result % self._capacity

    def put(self, key, value):
        """같은 키가 있으면 값만 교체하고, 새 키를 삽입했을 때만 확장 여부를 검사한다."""
        index = self._hash(key)
        bucket = self._buckets[index]

        current = bucket.head

        # 같은 버킷에 서로 다른 키가 있을 수 있으므로 키 자체를 비교한다.
        while current is not None:
            if current.data[0] == key:
                current.data = (key, value)
                return

            current = current.next

        bucket.insert_back((key, value))
        self._size += 1

        # 로드 팩터는 전체 키 수를 빈 버킷까지 포함한 버킷 수로 나눈 값이다.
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

        while current is not None:
            if current.data[0] == key:
                return current.data[1]
            current = current.next
        return None

    def remove(self, key):
        """키를 찾아 삭제하면 True, 해당 키가 없으면 False를 반환한다."""
        index = self._hash(key)
        bucket = self._buckets[index]

        current = bucket.head

        while current is not None:
            if current.data[0] == key:
                bucket.remove_node(current)
                # 버킷의 노드 수와 해시맵 전체 키 수는 각각 관리한다.
                self._size -= 1
                return True

            current = current.next

        return False

    def contains(self, key):
        """값이 None이면 키가 없는 경우와 구분할 수 없으므로 False를 반환한다."""
        return self.get(key) is not None

    def keys(self):
        """모든 버킷의 체인을 순회해 키 목록을 반환한다. 반환 순서는 보장하지 않는다."""
        result = []

        for bucket in self._buckets:
            current = bucket.head

            while current is not None:
                result.append(current.data[0])
                current = current.next

        return result

    def size(self):
        return self._size

    def _resize(self):
        """버킷 수를 두 배로 늘린 뒤 새 인덱스를 계산해 기존 항목을 재배치한다."""
        old_buckets = self._buckets

        self._capacity *= 2

        self._buckets = [
            DoublyLinkedList()
            for _ in range(self._capacity)
        ]

        # put을 호출하면 기존 키까지 새로 세므로 새 버킷에 직접 삽입한다.
        for bucket in old_buckets:
            current = bucket.head

            while current is not None:
                key, value = current.data

                index = self._hash(key)
                self._buckets[index].insert_back((key, value))

                current = current.next