# server.py
from .entry import Entry
from .structures.hash_map import HashMap
from .structures.linked_list import DoublyLinkedList
from .structures.min_heap import MinHeap


class MiniRedis:
    def __init__(self):
        self.storage = HashMap()
        self.lru = DoublyLinkedList()
        self.expiry_heap = MinHeap()

        self.used_memory = 0
        self.maxmemory = 0
        self.evicted_keys = 0

	def set(self, key, value):
		entry = self.storage.get(key)

		if entry is not None:
			# 기존 키 업데이트
			entry.value = value
			entry.expire_at = None

			self.lru.move_to_front(entry.lru_node)

		else:
			# 새로운 키 생성
			entry = Entry(key, value)

			entry.lru_node = self.lru.insert_front(key)

			self.storage.put(key, entry)

		return "OK"
        
	def get(self, key):
		entry = self.storage.get(key)

		if entry is None:
			return None

		self.lru.move_to_front(entry.lru_node)

		return entry.value

	def delete(self, key):
		entry = self.storage.get(key)

		if entry is None:
			return 0

		# LRU 연결 리스트에서 노드 삭제

		# 해시맵에서 데이터 삭제

    return 1

    def exists(self, key):
        if self.storage.contains(key):
            return 1

        return 0

    def dbsize(self):
        return self.storage.size()

    def keys(self):
        return self.storage.keys()