# Stack, Queue, Deque

Mini Redis (B5-1) 보너스 과제 — 스택, 큐, 덱의 동작 원리 및 활용

## 1. 개요

스택(Stack), 큐(Queue), 덱(Deque)은 데이터를 삽입하고 제거하는 순서를 정해 둔 선형 자료구조이다. 배열이나 연결 리스트를 기반으로 구현할 수 있으며, 어떤 위치에서 데이터를 삽입하고 제거할 수 있는지에 따라 구분된다.

이번 프로젝트에서 구현한 `DoublyLinkedList`는 head와 tail을 모두 관리하므로 세 자료구조의 핵심 연산을 O(1)에 수행할 수 있다.

## 2. 스택 (Stack)

### 개념

스택은 가장 마지막에 삽입한 데이터가 가장 먼저 제거되는 LIFO(Last In, First Out, 후입선출) 방식의 자료구조이다. 삽입과 제거 모두 같은 끝인 top에서 이루어진다.

```text
               top
                ↓
        [A] [B] [C]   ← push / pop
```

### 주요 연산

| 연산 | 설명 | 시간복잡도 |
| --- | --- | --- |
| push(item) | 스택의 top에 데이터 삽입 | O(1) |
| pop() | top의 데이터를 제거하고 반환 | O(1) |
| peek() / top() | top의 데이터를 삭제하지 않고 확인 | O(1) |
| is_empty() | 스택이 비어 있는지 확인 | O(1) |
| size() | 데이터의 개수 반환 | O(1) |

시간복잡도는 이중 연결 리스트를 사용하고 크기를 별도로 관리하는 경우를 기준으로 한다.

### 동작 예시

| 연산 | 스택 상태 (bottom → top) | 반환값 |
| --- | --- | --- |
| push(A) | A | — |
| push(B) | A, B | — |
| push(C) | A, B, C | — |
| peek() | A, B, C | C |
| pop() | A, B | C |
| pop() | A | B |

### 활용 사례

- 함수 호출 스택: 반환 주소, 지역 변수, 호출 문맥 등의 관리 (실제 저장 방식은 ABI와 컴파일러에 따라 다름)
- 인터럽트 처리: MCU에서 인터럽트 발생 시 실행 문맥 저장 및 복원
- 괄호 검사, 깊이 우선 탐색(DFS), 연산식 처리
- 명령어 취소(Undo)와 재실행(Redo): 두 개의 스택으로 구현 가능

참고로 자료구조의 스택과 프로그램의 스택 메모리는 관련된 개념이지만 동일한 것은 아니다. 스택 자료구조의 핵심은 후입선출 연산 규칙이다.

## 3. 큐 (Queue)

### 개념

큐는 가장 먼저 삽입한 데이터가 가장 먼저 제거되는 FIFO(First In, First Out, 선입선출) 방식의 자료구조이다. 뒤쪽(rear)에서 삽입하고 앞쪽(front)에서 제거한다.

```text
          front       rear
            ↓          ↓
dequeue ← [A] [B] [C] ← enqueue
```

### 주요 연산

| 연산 | 설명 | 시간복잡도 |
| --- | --- | --- |
| enqueue(item) | rear에 데이터 삽입 | O(1) |
| dequeue() | front의 데이터를 제거하고 반환 | O(1) |
| peek() / front() | 맨 앞 데이터를 삭제하지 않고 확인 | O(1) |
| is_empty() | 큐가 비어 있는지 확인 | O(1) |
| size() | 데이터의 개수 반환 | O(1) |

시간복잡도는 head와 tail을 가진 연결 리스트 또는 고정 크기 원형 버퍼를 기준으로 한다. Python 리스트의 첫 번째 요소를 `pop(0)`으로 삭제하면 뒤의 요소를 이동해야 하므로 O(N)이 된다.

### 동작 예시

| 연산 | 큐 상태 (front → rear) | 반환값 |
| --- | --- | --- |
| enqueue(A) | A | — |
| enqueue(B) | A, B | — |
| enqueue(C) | A, B, C | — |
| peek() | A, B, C | A |
| dequeue() | B, C | A |
| dequeue() | C | B |

### 활용 사례

- UART 수신 버퍼: 먼저 수신한 데이터를 먼저 처리
- FreeRTOS 태스크 간 메시지 전달
- 이벤트 및 요청 처리 순서 관리
- 너비 우선 탐색(BFS), 작업 대기열
- Pub/Sub 구독자별 메시지 대기열

임베디드 시스템에서는 고정 크기 배열과 읽기/쓰기 인덱스를 이용한 원형 버퍼(Ring Buffer)를 큐로 활용할 수 있다. 인덱스를 배열 끝에서 다시 0으로 순환시키므로 데이터를 매번 이동할 필요가 없다.

```text
다음 인덱스 = (현재 인덱스 + 1) % 버퍼 크기
```

원형 버퍼에서는 빈 상태와 가득 찬 상태를 구분해야 한다. 인터럽트와 메인 루프 또는 여러 태스크에서 동시에 접근한다면 생산자·소비자 간 동기화와 데이터 접근의 안전성도 고려해야 한다.

## 4. 덱 (Deque)

### 개념

덱은 Double-Ended Queue의 약자로 앞쪽(front)과 뒤쪽(back) 양쪽에서 데이터를 삽입하고 제거할 수 있는 자료구조이다.

```text
               front        back
                 ↓            ↓
삽입·제거  ↔   [A] [B] [C]   ↔  삽입·제거
```

### 주요 연산

| 연산 | 설명 | 시간복잡도 |
| --- | --- | --- |
| push_front(item) | 맨 앞에 삽입 | O(1) |
| push_back(item) | 맨 뒤에 삽입 | O(1) |
| pop_front() | 맨 앞 데이터 제거 및 반환 | O(1) |
| pop_back() | 맨 뒤 데이터 제거 및 반환 | O(1) |
| front() / back() | 양 끝 데이터 확인 | O(1) |
| is_empty() / size() | 빈 상태 및 크기 확인 | O(1) |

시간복잡도는 이중 연결 리스트를 사용하는 경우를 기준으로 한다. 중간 노드를 값으로 검색하는 연산은 O(N)이지만, 해당 노드의 참조를 알고 있으면 삭제는 O(1)이다.

### 동작 예시

| 연산 | 덱 상태 (front → back) | 반환값 |
| --- | --- | --- |
| push_back(A) | A | — |
| push_back(B) | A, B | — |
| push_front(C) | C, A, B | — |
| pop_back() | C, A | B |
| pop_front() | A | C |

### 활용 사례

- 양쪽에서 삽입 및 삭제해야 하는 작업 목록
- 슬라이딩 윈도우의 최솟값·최댓값 관리 (단조 덱)
- 최근 데이터 기록 및 제한된 크기의 이력 관리
- 스택 또는 큐의 연산 규칙을 모두 지원하는 저장 구조

## 5. 비교

| 구분 | Stack | Queue | Deque |
| --- | --- | --- | --- |
| 처리 순서 | LIFO | FIFO | 양쪽 끝에서 선택 |
| 삽입 위치 | top | rear | front, back |
| 제거 위치 | top | front | front, back |
| A, B, C 순서로 삽입 후 제거 | C, B, A | A, B, C | 어느 끝에서 제거하느냐에 따라 달라짐 |
| 대표 용도 | 함수 호출, DFS | 메시지, BFS | 양방향 작업 관리 |
| C++ 표준 컨테이너/어댑터 | std::stack | std::queue | std::deque |

덱에서 같은 끝으로 삽입·삭제하면 스택처럼, 서로 반대쪽 끝으로 삽입·삭제하면 큐처럼 사용할 수 있다.

## 6. 기존 DoublyLinkedList를 활용하는 방법

현재 Mini Redis에서 구현한 연결 리스트에는 다음 메서드가 존재한다.

| 기존 메서드 | 역할 |
| --- | --- |
| insert_front(data) | head에 노드 삽입 |
| insert_back(data) | tail에 노드 삽입 |
| remove_front() | head 노드 삭제 및 반환 |
| remove_back() | tail 노드 삭제 및 반환 |
| remove_node(node) | 참조를 알고 있는 노드 삭제 |
| move_to_front(node) | 특정 노드를 head로 이동 |
| size() | 전체 노드 개수 반환 |

이를 활용하면 내부 자료구조를 새로 구현할 필요 없이 각 자료구조의 연산 규칙에 맞는 API를 만들 수 있다.

| 자료구조 | 삽입 | 삭제 | 조회 |
| --- | --- | --- | --- |
| Stack | insert_back() | remove_back() | tail.data |
| Queue | insert_back() | remove_front() | head.data |
| Deque | insert_front(), insert_back() | remove_front(), remove_back() | head.data, tail.data |

다음은 기존 `DoublyLinkedList`를 재사용하는 예시 코드이다. 기존 삭제 함수는 삭제한 Node 객체를 반환하기 때문에 실제 데이터는 `node.data`를 통해 반환한다. 빈 자료구조에서 삭제하거나 조회하면 None을 반환하도록 설계하였다.

```python
from mini_redis.structures.linked_list import DoublyLinkedList


class Stack:
    """연결 리스트 기반 LIFO 스택."""

    def __init__(self):
        self._list = DoublyLinkedList()

    def push(self, item):
        self._list.insert_back(item)

    def pop(self):
        node = self._list.remove_back()
        return node.data if node is not None else None

    def peek(self):
        node = self._list.tail
        return node.data if node is not None else None

    def size(self):
        return self._list.size()

    def is_empty(self):
        return self.size() == 0


class Queue:
    """연결 리스트 기반 FIFO 큐."""

    def __init__(self):
        self._list = DoublyLinkedList()

    def enqueue(self, item):
        self._list.insert_back(item)

    def dequeue(self):
        node = self._list.remove_front()
        return node.data if node is not None else None

    def peek(self):
        node = self._list.head
        return node.data if node is not None else None

    def size(self):
        return self._list.size()

    def is_empty(self):
        return self.size() == 0


class Deque:
    """연결 리스트 기반 양방향 큐."""

    def __init__(self):
        self._list = DoublyLinkedList()

    def push_front(self, item):
        self._list.insert_front(item)

    def push_back(self, item):
        self._list.insert_back(item)

    def pop_front(self):
        node = self._list.remove_front()
        return node.data if node is not None else None

    def pop_back(self):
        node = self._list.remove_back()
        return node.data if node is not None else None

    def front(self):
        node = self._list.head
        return node.data if node is not None else None

    def back(self):
        node = self._list.tail
        return node.data if node is not None else None

    def size(self):
        return self._list.size()

    def is_empty(self):
        return self.size() == 0
```

위 코드는 학습 및 향후 확장을 위한 구현 예시이며, 현재 Mini Redis 필수 기능에 추가되거나 실행 검증된 코드가 아니다. None을 일반 데이터로 저장하는 경우에는 빈 상태와 구분할 수 있도록 예외 또는 별도의 상태 반환 방식을 사용할 수 있다.

### 배열과 연결 리스트 구현의 차이

| 항목 | 배열/원형 버퍼 | 이중 연결 리스트 |
| --- | --- | --- |
| 용량 | 고정 또는 확장 필요 | 노드 단위로 확장 |
| 인덱스 접근 | O(1) | O(N) |
| 메모리 오버헤드 | 비교적 적음 | 노드마다 prev, next 등 추가 비용 |
| 메모리 배치 | 연속된 요소 또는 참조 슬롯 | 노드별로 분산될 수 있음 |
| 끝에서 삽입·삭제 | 적절한 배열 구조에서 O(1), 동적 확장 비용 별도 | 노드 참조를 알면 O(1) |

C++에서는 표준 라이브러리의 `std::stack`, `std::queue`, `std::deque`를 사용할 수 있지만 이번 과제에서는 자료구조의 내부 동작을 학습하기 위해 직접 구현한 연결 리스트를 재사용하는 방식을 고려한다.

## 7. Mini Redis에서의 활용 방안

### LRU 사용 순서 관리

현재 LRU 연결 리스트는 head에 가장 최근 사용한 키(MRU), tail에 가장 오래 사용하지 않은 키(LRU)를 유지한다.

```text
head (MRU)                    tail (LRU)
    ↓                              ↓
   [C]       <--> [B] <-->        [A]

GET A
   [A]       <--> [C] <-->        [B]
```

양쪽 끝의 삽입과 제거를 활용한다는 점에서 덱과 유사하지만, 해시맵에 저장된 노드 참조를 이용하여 임의의 중간 노드를 맨 앞으로 이동하는 기능까지 제공한다는 차이가 있다. 따라서 일반적인 덱만으로는 LRU의 평균 O(1) 갱신을 보장할 수 없으며, 해시맵과 노드 참조의 결합이 핵심이다.

### Pub/Sub 메시지 처리

보너스 과제인 Pub/Sub에서는 채널에 메시지가 발행되면 각 구독자의 큐에 메시지를 추가하는 방식으로 확장할 수 있다.

```text
                 PUBLISH channel message
                            |
                         Channel
                       /         \
                      v           v
                Subscriber A   Subscriber B
                Queue: M1,M2   Queue: M1,M2
```

각 구독자는 큐에서 먼저 들어온 메시지부터 순서대로 꺼낼 수 있다. 실제 Redis의 Pub/Sub와 달리 이 방식은 CLI 학습용 설계 예시이며, 네트워크 통신이나 동시성은 별도로 구현하지 않는다.

### 명령어 히스토리

덱을 활용하여 일정 개수의 최근 명령어를 저장하고, 용량을 초과하면 가장 오래된 명령어를 제거하는 기능으로 확장할 수 있다. 예를 들어 뒤에 새로운 명령어를 삽입하고 앞에서 오래된 명령어를 제거한다.

## 8. 학습 결과 및 정리

- 스택은 LIFO, 큐는 FIFO, 덱은 양쪽 끝에서 삽입 및 제거가 가능하다는 차이가 있다.
- 기존 이중 연결 리스트를 활용하면 각 자료구조의 주요 삽입·삭제 연산을 O(1)에 구현할 수 있다.
- 자료구조를 선택할 때는 시간복잡도뿐 아니라 메모리 오버헤드, 저장 순서, 용량 제한도 고려해야 한다.
- MCU의 통신 버퍼와 RTOS 메시지 큐 등에도 동일한 자료구조의 원리가 활용된다.
- Mini Redis의 LRU와 추가 Pub/Sub 기능 설계에서 자료구조의 특성을 적용할 수 있다.
