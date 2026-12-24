import time
from .entry import Entry
from .structures.hash_map import HashMap
from .structures.linked_list import DoublyLinkedList
from .structures.min_heap import MinHeap
from functools import wraps

def purge_before(func):
	"""명령어 실행 전에 만료된 키를 자동으로 정리하는 데코레이터."""
	@wraps(func)
	def wrapper(self, *args, **kwargs):
		self._purge_expired()
		return func(self, *args, **kwargs)

	return wrapper

class MiniRedis:
	"""해시맵에 문자열을 저장하고 이중 연결 리스트로 사용 순서를, 최소 힙으로 만료 시각을 관리한다."""

	def __init__(self):
		self.storage = HashMap()
		self.lru = DoublyLinkedList()
		self.expiry_heap = MinHeap()

		self.used_memory = 0
		self.maxmemory = 0
		self.evicted_keys = 0

	@purge_before
	def set(self, key, value):
		"""값을 저장하고 최근 사용 순서를 갱신한다. 기존 키를 덮어쓰면 TTL을 해제한다."""
		new_size = self._entry_size(key, value)

		# 단일 항목이 한도를 넘으면 기존 값과 TTL, LRU 순서를 바꾸기 전에 거절한다.
		if self.maxmemory > 0 and new_size > self.maxmemory:
			return "(error) OOM command not allowed when used_memory > 'maxmemory'"

		entry = self.storage.get(key)

		if entry is not None:
			# 아래에서 새 크기를 더하므로 덮어쓰기 전에 기존 크기를 먼저 뺀다.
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

		self.used_memory += new_size

		self._evict_if_needed()

		return "OK"

	@purge_before
	def get(self, key):
		"""키가 유효하면 LRU 순서를 갱신하고 값을 반환한다. 키가 없으면 None을 반환한다."""
		entry = self.storage.get(key)

		if entry is None:
			return None

		self.lru.move_to_front(entry.lru_node)

		return entry.value

	def _delete_entry(self, key):
		"""해시맵과 LRU에서 키를 제거하고 메모리 사용량을 차감한다. 만료 검사는 호출자가 맡는다."""
		entry = self.storage.get(key)

		if entry is None:
			return 0

		self.used_memory -= self._entry_size(
			entry.key, entry.value
		)
		self.lru.remove_node(entry.lru_node)
		self.storage.remove(entry.key)
		return 1

	@purge_before
	def exists(self, key):
		"""LRU 순서를 바꾸지 않고 유효한 키가 있으면 1, 없으면 0을 반환한다."""
		if self.storage.contains(key):
			return 1
		return 0

	@purge_before
	def dbsize(self):
		"""만료된 키를 정리한 뒤 남은 키 수를 반환한다."""
		return self.storage.size()

	@purge_before
	def keys(self):
		"""만료된 키를 제외한 전체 키 목록을 반환한다."""
		return self.storage.keys()
	
	def _entry_size(self, key, value):
		"""키와 값의 UTF-8 바이트 수만 합산한다. 노드와 버킷 등 자료구조 비용은 제외한다."""
		return len(key.encode("utf-8")) + len(value.encode("utf-8"))

	def _evict_if_needed(self):
		"""사용량이 제한 이내로 줄어들 때까지 가장 오래 사용하지 않은 키부터 제거한다."""
		while self.maxmemory > 0 and self.used_memory > self.maxmemory:
			# 성공한 SET과 GET이 최근 사용한 키를 head로 옮기므로 tail이 제거 대상이다.
			lru_key =  self.lru.tail.data
			self._delete_entry(lru_key)
			# DEL이나 TTL 만료는 이 횟수에 포함하지 않는다.
			self.evicted_keys += 1

	@purge_before
	def config_set_maxmemory(self, size):
		"""바이트 단위의 제한을 즉시 적용한다. 0은 무제한을 의미한다."""
		if size < 0:
			return "(error) ERR value is not an integer or out of range"

		self.maxmemory = size
		self._evict_if_needed()

		return "OK"

	@purge_before
	def info_memory(self):
		"""만료 항목을 정리한 뒤 현재 사용량, 메모리 제한, 누적 LRU 제거 횟수를 반환한다."""
		return (
			f"used_memory:{self.used_memory}\n"
			f"maxmemory:{self.maxmemory}\n"
			f"evicted_keys:{self.evicted_keys}"
		)

	@purge_before
	def expire(self, key, seconds):
		"""키가 있으면 TTL을 설정하고 1을 반환한다. 0초 이하는 즉시 삭제하며, 없는 키는 0을 반환한다."""

		entry = self.storage.get(key)

		if entry is None:
			return 0

		if seconds <= 0:
			self._delete_entry(key)
			return 1

		# 시스템 시계가 바뀌어도 남은 시간이 달라지지 않도록 단조 시계를 쓴다.
		entry.expire_at = time.monotonic() + seconds

		# TTL을 재설정하면 새 만료 시각만 추가하고 이전 기록은 나중에 힙에서 꺼낼 때 검사한다.
		self.expiry_heap.push((entry.expire_at, key))

		return 1

	@purge_before
	def delete(self, key):
		"""만료된 키를 먼저 정리하고 요청한 키를 삭제하면 1, 없으면 0을 반환한다."""
		return self._delete_entry(key)

	def _purge_expired(self):
		"""만료된 키를 정리한 뒤 TTL 계산에 쓸 동일한 기준 시각을 반환한다."""
		now = time.monotonic()

		while self.expiry_heap.size() > 0:
			expire_at, key = self.expiry_heap.peek()

			# 가장 이른 만료 시각이 미래라면 이번에 더 처리할 항목이 없다.
			if expire_at > now:
				break

			self.expiry_heap.pop()

			entry = self.storage.get(key)

			# DEL이나 LRU 제거 이후에도 힙에 만료 기록이 남아 있을 수 있다.
			if entry is None:
				continue

			# SET으로 TTL이 해제되거나 EXPIRE로 시각이 바뀌었다면 이전 기록만 버린다.
			if entry.expire_at != expire_at:
				continue

			# delete()를 호출하면 만료 검사가 재귀적으로 실행되므로 공통 삭제 함수를 사용한다.
			self._delete_entry(key)

		return now

	def ttl(self, key):
		"""남은 초의 소수점 이하는 버린다. 키가 없으면 -2, 만료 시각이 없으면 -1을 반환한다."""
		now = self._purge_expired()

		entry = self.storage.get(key)

		if entry is None:
			return -2
		if entry.expire_at is None:
			return -1
		return int(entry.expire_at - now)
