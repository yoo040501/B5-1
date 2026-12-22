class Node:
    """데이터와 앞뒤 노드의 참조를 보관한다."""

    def __init__(self, data):
        self.data = data
        self.prev = None
        self.next = None


class DoublyLinkedList:
    """양 끝과 노드 수를 관리한다. 해시맵의 각 버킷과 LRU 목록은 별도 리스트를 사용한다."""

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def insert_front(self, data):
        """맨 앞에 새 노드를 연결하고 해당 노드를 반환한다."""
        new_node = Node(data)

        if self.head is not None:
            new_node.next = self.head
            self.head.prev = new_node
            self.head = new_node
        else:
            self.head = new_node
            self.tail = new_node

        self._size += 1
        return new_node
    
    def insert_back(self, data):
        """맨 뒤에 새 노드를 연결하고 해당 노드를 반환한다."""
        new_node = Node(data)
        
        if self.tail is not None:
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node
        else:
            self.head = new_node
            self.tail = new_node

        self._size += 1
        return new_node

    def remove_front(self):
        """첫 노드를 분리해 반환한다. 빈 리스트이면 None을 반환한다."""
        if self.head is None:
            return None

        return self.remove_node(self.head)

    def remove_back(self):
        """마지막 노드를 분리해 반환한다. 빈 리스트이면 None을 반환한다."""
        if self.tail is None:
            return None

        return self.remove_node(self.tail)
    
    def remove_node(self, node):
        """이 리스트에 속한 노드의 참조를 받아 O(1)에 분리하고 반환한다."""
        # 유일한 노드를 지울 때는 두 분기의 else가 모두 실행되어 양 끝이 비워진다.
        if node.prev is not None:
            node.prev.next = node.next
        else:
            self.head = node.next

        if node.next is not None:
            node.next.prev = node.prev
        else:
            self.tail = node.prev 
        node.prev = None
        node.next = None

        self._size -= 1
        return node
 

    def move_to_front(self, node):
        """이 리스트에 속한 노드를 맨 앞으로 옮기고 나머지 노드의 상대적 순서를 유지한다."""
        if node is self.head:
            return node

        # Entry.lru_node가 계속 유효하도록 분리한 노드 자체를 다시 연결한다.
        self.remove_node(node)

        node.next = self.head
        self.head.prev = node
        self.head = node

        # remove_node에서 감소한 개수를 복구한다.
        self._size += 1
        return node

    def size(self):
        return self._size