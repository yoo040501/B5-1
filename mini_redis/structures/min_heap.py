class MinHeap:
    """완전 이진 트리를 배열로 표현하고, 부모가 자식보다 작거나 같도록 유지한다."""

    def __init__(self):
        self._data = []

    def push(self, item):
        """새 항목을 배열 끝에 넣고 부모 방향으로 힙 조건을 복구한다."""
        self._data.append(item)
        self._heapify_up(len(self._data) - 1)

    def pop(self):
        """최솟값을 제거해 반환한다. 빈 힙이면 None을 반환한다."""
        if len(self._data) == 0:
            return None

        min_item = self._data[0]
        last_item = self._data.pop()

        if len(self._data) > 0:
            # 마지막 항목으로 루트를 채우면 나머지 원소를 한 칸씩 옮길 필요가 없다.
            self._data[0] = last_item
            self._heapify_down(0)

        return min_item

    def peek(self):
        """최솟값을 제거하지 않고 O(1)에 확인한다. 빈 힙이면 None을 반환한다."""
        if len(self._data) == 0:
            return None

        return self._data[0]

    def size(self):
        return len(self._data)

    def _heapify_up(self, index):
        """현재 항목이 부모보다 작은 동안 두 항목을 교환하며 위로 이동한다."""
        while index > 0:
            parent = (index - 1) // 2
            
            if (self._data[parent] > self._data[index]):
                self._data[index], self._data[parent] = \
                    self._data[parent], self._data[index]

                index = parent
            else :
                break

    def _heapify_down(self, index):
        """현재 항목과 두 자식 중 가장 작은 항목을 선택하며 아래로 내려간다."""
        size = len(self._data)

        while True:
            left = index * 2 + 1
            right = index * 2 + 2
            smallest = index

            if left < size and self._data[left] < self._data[smallest]:
                smallest = left

            # 왼쪽 자식만 있을 수 있다. 오른쪽이 있으면 앞서 고른 최솟값과 비교한다.
            if right < size and self._data[right] < self._data[smallest]:
                smallest = right

            if smallest == index:
                break

            self._data[index], self._data[smallest] = \
                self._data[smallest], self._data[index]
            index = smallest