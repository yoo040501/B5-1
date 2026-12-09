# linked_list.py

class Node:
    def __init__(self, data):
        self.data = data
        self.prev = None
        self.next = None


class DoublyLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def insert_front(self, data):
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
        if self.head is None:
            return None

        return self.remove_node(self.head)

    def remove_back(self):
        if self.tail is None:
            return None

        return self.remove_node(self.tail)
    
    def remove_node(self, node):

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
        if node is self.head:
            return node

        self.remove_node(node)

        node.next = self.head
        self.head.prev = node
        self.head = node

        self._size += 1
        return node

    def size(self):
        return self._size