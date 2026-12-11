class MinHeap:
    def __init__(self):
        self._data = []

    def push(self, item):
        pass

    def pop(self):
        pass

    def peek(self):
        if len(self._data) == 0:
            return None

        return self._data[0]

    def size(self):
        return len(self._data)

    def _heapify_up(self, index):
        pass

    def _heapify_down(self, index):
        pass