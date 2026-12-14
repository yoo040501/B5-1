class MinHeap:
    def __init__(self):
        self._data = []

    def push(self, item):
        self._data.append(item)
        self._heapify_up(len(self._data) - 1)

    def pop(self):
        if len(self._data) == 0:
            return None

        min_item = self._data[0]
        last_item = self._data.pop()

        if len(self._data) > 0:
            self._data[0] = last_item
            self._heapify_down(0)

        return min_item

    def peek(self):
        if len(self._data) == 0:
            return None

        return self._data[0]

    def size(self):
        return len(self._data)

    def _heapify_up(self, index):
        while index > 0:
            parent = (index - 1) // 2
            
            # 부모 노드보다 현재 노드가 작으면 교환
            if (self._data[parent] > self._data[index]):
                self._data[index], self._data[parent] = \
                    self._data[parent], self._data[index]

                index = parent
            else :
                break

    def _heapify_down(self, index):
        size = len(self._data)

        while True:
            left = index * 2 + 1
            right = index * 2 + 2
            smallest = index

            if left < size and self._data[left] < self._data[smallest]:
                smallest = left

            if right < size and self._data[right] < self._data[smallest]:
                smallest = right

            if smallest == index:
                break

            self._data[index], self._data[smallest] = \
                self._data[smallest], self._data[index]
            index = smallest