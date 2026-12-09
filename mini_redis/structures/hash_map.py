from .linked_list import DoublyLinkedList


class HashMap:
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

        # 로드 팩터 확인
        if self._size / self._capacity > self._load_factor:
            self._resize()

    def get(self, key):
        pass

    def remove(self, key):
        pass

    def contains(self, key):
        pass

    def keys(self):
        pass

    def size(self):
        return self._size

    def _resize(self):
        pass