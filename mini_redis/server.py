# server.py
import time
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
		self._purge_expired()
		new_size = self._entry_size(key, value)

		# 단일 데이터 자체가 메모리 제한을 초과하는 경우
		if self.maxmemory > 0 and new_size > self.maxmemory:
			return "(error) OOM command not allowed when used_memory > 'maxmemory'"

		entry = self.storage.get(key)

		if entry is not None:
			# 기존 데이터의 메모리 차감
			self.used_memory -= self._entry_size(
				entry.key, entry.value
			)

			entry.value = value
			entry.expire_at = None

			self.lru.move_to_front(entry.lru_node)

		else:
			entry = Entry(key, value)
			entry.lru_node = self.lru.insert_front(key)

			self.storage.put(key, entry)

		# 새로운 데이터 크기 반영
		self.used_memory += new_size

		# 메모리 초과 시 LRU 제거
		self._evict_if_needed()

		return "OK"
        
	def get(self, key):
		self._purge_expired()
		entry = self.storage.get(key)

		if entry is None:
			return None

		self.lru.move_to_front(entry.lru_node)

		return entry.value

	def _delete_entry(self, key):
		entry = self.storage.get(key)

		if entry is None:
			return 0

		# 메모리 사용량 감소
		self.used_memory -= self._entry_size(
			entry.key, entry.value
		)
		# LRU 연결 리스트에서 노드 삭제
		self.lru.remove_node(entry.lru_node)
		# 해시맵에서 데이터 삭제
		self.storage.remove(entry.key)
		return 1

	def exists(self, key):
		self._purge_expired()
		if self.storage.contains(key):
			return 1
		return 0

	def dbsize(self):
		self._purge_expired()
		return self.storage.size()

	def keys(self):
		self._purge_expired()
		return self.storage.keys()
	
	def _entry_size(self, key, value):
		return len(key.encode("utf-8")) + len(value.encode("utf-8"))

	def _evict_if_needed(self):
		while self.maxmemory > 0 and self.used_memory > self.maxmemory:
			# LRU에서 가장 오래된 키 가져오기
			lru_key =  self.lru.tail.data
			# 해당 키 삭제
			self._delete_entry(lru_key)
			# evicted_keys 증가
			self.evicted_keys += 1

	def config_set_maxmemory(self, size):
		self._purge_expired()
		if size < 0:
			return "(error) ERR value is not an integer or out of range"

		self.maxmemory = size
		self._evict_if_needed()

		return "OK"

	def info_memory(self):
		self._purge_expired()
		return (
			f"used_memory:{self.used_memory}\n"
			f"maxmemory:{self.maxmemory}\n"
			f"evicted_keys:{self.evicted_keys}"
		)

	def expire(self, key, seconds):
		self._purge_expired()

		entry = self.storage.get(key)

		# 존재하지 않는 키
		if entry is None:
			return 0

		# 즉시 만료
		if seconds <= 0:
			self._delete_entry(key)
			return 1

		# 만료 시간 설정
		entry.expire_at = time.monotonic() + seconds #시스템 시간 변경에 영향을 받지 않는 시간 기준

		# 최소 힙에 만료 정보 추가
		self.expiry_heap.push((entry.expire_at, key))

		return 1

	def delete(self, key):
		self._purge_expired()
		return self._delete_entry(key)

	def _purge_expired(self):
		now = time.monotonic()

		while self.expiry_heap.size() > 0:
			expire_at, key = self.expiry_heap.peek()

			# 아직 만료되지 않았다면 종료
			if expire_at > now:
				break

			# 힙에서 만료 항목 제거
			self.expiry_heap.pop()

			entry = self.storage.get(key)

			# 이미 삭제된 데이터
			if entry is None:
				continue

			# 오래된 만료 정보
			if entry.expire_at != expire_at:
				continue

			# 실제 데이터 삭제
			self._delete_entry(key)

		return now

	def ttl(self, key):
		now = self._purge_expired()

		entry = self.storage.get(key)

		# 키가 존재하지 않는 경우
		if entry is None:
			return -2
		# 만료 시간이 설정되지 않은 경우
		if entry.expire_at is None:
			return -1
		# 남은 시간 계산 및 정수 반환
		return int(entry.expire_at - now)
