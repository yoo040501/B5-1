class Entry:
    """키와 값, 만료 시각, LRU 리스트의 노드 참조를 한 곳에 보관한다."""

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.expire_at = None
        # 노드 참조를 저장해 두면 조회할 때마다 LRU 리스트를 탐색할 필요가 없다.
        self.lru_node = None