class Entry:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.expire_at = None
        self.lru_node = None