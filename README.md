# Mini Redis

Python으로 Redis의 핵심 자료구조와 메모리 관리 기능을 직접 구현한 CLI 기반 In-Memory Key-Value 저장소입니다.

Python의 `dict`, `set`, `collections`를 사용하여 저장소를 대체하지 않고, 이중 연결 리스트(Doubly Linked List), 해시맵(HashMap), 최소 힙(Min Heap)을 직접 구현했습니다. 이를 기반으로 문자열 데이터 저장 및 조회, LRU 캐시 제거 정책, TTL 만료 관리 기능을 제공합니다.

## 1. 프로젝트 목표

- 해시 함수, 해시 충돌 및 체이닝 방식의 동작 원리 이해
- 해시맵과 이중 연결 리스트를 결합한 평균 O(1) LRU 갱신 구현
- 최소 힙을 활용한 효율적인 TTL 만료 관리
- 제한된 메모리 환경에서 데이터 저장, 제거 및 사용량 관리
- REPL 기반 명령어 처리 및 예외 처리 구현

## 2. 개발 환경 및 실행 방법

| 항목 | 내용 |
| --- | --- |
| Language | Python 3.8 이상 |
| Interface | CLI / REPL |
| Storage | In-Memory |
| Dependencies | Python 표준 라이브러리 |
| Test | `assert`, `unittest.mock` |

프로젝트 루트 디렉터리에서 다음 명령어를 실행합니다.

```bash
python3 -m mini_redis
```

실행 결과:

```text
mini-redis> SET user:1 "Hello World"
OK
mini-redis> GET user:1
"Hello World"
mini-redis> exit
```

`exit`, `quit`, Ctrl+C, Ctrl+D로 프로그램을 종료할 수 있습니다.

## 3. 프로젝트 구조

```text
B5-1/
├── README.md
├── mini_redis/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── entry.py
│   ├── server.py
│   └── structures/
│       ├── __init__.py
│       ├── linked_list.py
│       ├── hash_map.py
│       └── min_heap.py
└── tests/
    ├── __init__.py
    ├── test_linked_list.py
    ├── test_hash_map.py
    ├── test_min_heap.py
    ├── test_server.py
    ├── test_lru.py
    ├── test_memory.py
    ├── test_ttl.py
    └── test_integration.py
```

| 파일 | 역할 |
| --- | --- |
| `__main__.py` | 패키지 실행 진입점 |
| `cli.py` | 사용자 입력, 명령어 파싱, 인자 검증 및 결과 출력 |
| `server.py` | Redis 명령어 실행, LRU, TTL, 메모리 관리 |
| `entry.py` | 키, 값, 만료 시간, LRU 노드 참조 관리 |
| `linked_list.py` | 이중 연결 리스트 및 노드 구현 |
| `hash_map.py` | 해시 함수, 체이닝, 로드 팩터 및 버킷 확장 |
| `min_heap.py` | 배열 기반 최소 힙 구현 |
| `tests/` | 자료구조별 테스트 및 통합 테스트 |

## 4. 지원 명령어

| 명령어 | 설명 | 반환값 예시 |
| --- | --- | --- |
| `SET key value` | 데이터 저장 또는 덮어쓰기, LRU 갱신, 기존 TTL 초기화 | `OK` |
| `GET key` | 데이터 조회 및 LRU 갱신 | `"value"`, `(nil)` |
| `DEL key` | 데이터 삭제 | `(integer) 1`, `(integer) 0` |
| `EXISTS key` | 키 존재 여부 확인 | `(integer) 1`, `(integer) 0` |
| `DBSIZE` | 현재 저장된 키 개수 조회 | `(integer) N` |
| `KEYS` | 전체 키 목록 조회 (패턴 매칭 미지원) | 키 목록, `(empty array)` |
| `CONFIG SET maxmemory bytes` | 최대 메모리 용량 설정 (0은 무제한) | `OK` |
| `INFO memory` | 메모리 사용량, 제한, 자동 제거 횟수 조회 | `used_memory:N` 등 |
| `EXPIRE key seconds` | 키의 만료 시간 설정 | `(integer) 1`, `(integer) 0` |
| `TTL key` | 키의 남은 유효기간 조회 | `(integer) N`, `-1`, `-2` |

명령어는 대소문자를 구분하지 않지만 키와 값은 구분합니다. `shlex.split()`을 사용하여 큰따옴표로 감싼 공백 포함 문자열도 처리합니다.

## 5. 전체 시스템 구조

```mermaid
flowchart TD
    U[사용자 명령어] --> CLI[CLI / REPL]
    CLI --> S[MiniRedis]
    S --> H[HashMap - 데이터 저장 및 검색]
    S --> L[DoublyLinkedList - LRU 순서 관리]
    S --> M[MinHeap - TTL 만료 관리]
    H --> E[Entry 객체]
    E -->|lru_node 참조| L
    M -->|expire_at, key| H
    S --> C[메모리 사용량 및 제거 횟수]
    S -->|반환값| CLI
    CLI --> O[Redis 스타일 결과 출력]
```

해시맵에는 `(key, Entry 객체)`를 저장합니다. `Entry` 객체는 실제 값과 만료 시간, LRU 연결 리스트의 노드 참조를 관리합니다. LRU 연결 리스트에는 키를 저장하며, 최소 힙에는 `(expire_at, key)` 튜플을 저장합니다.

```python
class Entry:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.expire_at = None
        self.lru_node = None
```

## 6. 핵심 자료구조

### 6.1. 이중 연결 리스트 (Doubly Linked List)

각 노드가 `prev`, `next`, `data`를 가지며 리스트는 `head`, `tail`, `_size`를 관리합니다.

```text
head                           tail
  ↓                              ↓
[A]  <-->  [B]  <-->  [C]  <-->  [D]
```

구현한 주요 연산은 `insert_front`, `insert_back`, `remove_front`, `remove_back`, `remove_node`, `move_to_front`입니다.

노드의 참조를 이미 알고 있다면 앞뒤 노드의 연결 관계만 수정하므로 삽입, 삭제, 이동을 O(1)에 수행할 수 있습니다. 노드의 값을 기준으로 직접 탐색하는 경우에는 O(N)이 필요합니다.

해시맵의 충돌 해결과 LRU 사용 순서 관리를 위해 동일한 연결 리스트 클래스를 별도의 객체로 재사용합니다.

### 6.2. 해시맵 (HashMap)

버킷 배열과 이중 연결 리스트를 결합한 체이닝 방식의 해시맵입니다.

```text
_buckets
[0] --> Empty
[1] --> (A, 10) <--> (I, 20) <--> (Q, 30)
[2] --> (B, 40)
[3] --> Empty
 ...
[7] --> Empty
```

키를 해시 함수로 정수로 변환하고 현재 버킷 개수로 나눈 나머지를 인덱스로 사용합니다.

```python
def _hash(self, key):
    result = 0

    for char in key:
        result = (result * 31 + ord(char)) & 0xFFFFFFFF

    return result % self._capacity
```

- 초기 버킷 개수: 8
- 해시값은 비트 마스크를 사용해 32비트 범위로 제한
- 해시 충돌 발생 시 같은 버킷의 연결 리스트에서 키를 비교
- 로드 팩터(`_size / _capacity`)가 0.75를 초과하면 버킷 개수를 2배 확장
- 확장 시 새로운 버킷 개수에 맞게 모든 키의 인덱스를 다시 계산(Rehashing)

해시 분포가 균등하고 키 길이가 일정하다고 가정하면 조회와 삭제는 평균 O(1)입니다. 충돌이 특정 버킷에 집중되는 경우에는 최악 O(N)이 될 수 있습니다.

### 6.3. 최소 힙 (Min Heap)

완전 이진 트리를 배열로 표현하고, 부모 노드의 값이 자식 노드의 값보다 작거나 같도록 유지합니다.

```text
          3
        /   \
       5     8
      / \   / \
    12  10 15  20

Array: [3, 5, 8, 12, 10, 15, 20]
```

배열 인덱스로 부모와 자식의 위치를 계산합니다.

```python
parent = (index - 1) // 2
left = index * 2 + 1
right = index * 2 + 2
```

- `push()`: 배열 끝에 삽입 후 `_heapify_up()` 수행
- `pop()`: 루트를 제거하고 마지막 요소를 루트로 이동한 후 `_heapify_down()` 수행
- `peek()`: 루트의 최솟값을 O(1)에 확인

TTL 관리에서는 `(expire_at, key)` 형태의 튜플을 저장하므로 가장 먼저 만료될 항목을 루트에서 확인할 수 있습니다.

## 7. LRU 및 메모리 관리

### 7.1. LRU (Least Recently Used)

가장 오래 사용하지 않은 데이터를 먼저 제거하는 정책입니다. `head`는 가장 최근 사용한 데이터(MRU), `tail`은 가장 오래 사용하지 않은 데이터(LRU)를 가리킵니다.

```text
SET A Apple
SET B Banana
SET C Cherry

head                tail
 [C] <--> [B] <--> [A]

GET A

head                tail
 [A] <--> [C] <--> [B]
```

`SET` 또는 성공한 `GET`에서 해시맵으로 Entry를 조회하고, Entry에 저장된 `lru_node` 참조를 사용해 `move_to_front()`를 수행합니다. 연결 리스트 전체를 탐색할 필요가 없어 LRU 순서 갱신은 평균 O(1)입니다.

`EXISTS`, `KEYS`, `DBSIZE`, `EXPIRE`, `TTL`은 사용 순서를 갱신하지 않습니다. 삭제 시에는 해시맵과 LRU 연결 리스트에서 모두 제거합니다.

### 7.2. 메모리 사용량 계산

메모리 사용량은 과제에서 지정한 UTF-8 바이트 기준으로 계산합니다. Python 객체, 버킷, 노드 및 포인터의 오버헤드는 제외합니다.

```python
def _entry_size(self, key, value):
    return len(key.encode("utf-8")) + len(value.encode("utf-8"))
```

| 변수 | 설명 |
| --- | --- |
| `used_memory` | 현재 저장된 키와 값의 UTF-8 바이트 합계 |
| `maxmemory` | 최대 메모리 용량 (0은 무제한) |
| `evicted_keys` | 메모리 제한으로 자동 제거된 키의 누적 개수 |

새로운 데이터를 저장할 때는 사용량을 증가시키고, 덮어쓰기 시 기존 크기를 차감한 뒤 새 크기를 반영합니다. 삭제 및 TTL 만료 시에는 해당 데이터의 크기를 차감합니다.

### 7.3. LRU 자동 제거 및 OOM

`SET` 수행 후 메모리 제한을 초과하면 LRU의 `tail`부터 제한을 만족할 때까지 반복적으로 삭제합니다.

단일 엔트리 자체가 메모리 제한을 초과할 경우에는 저장 전에 OOM 에러를 반환합니다. 기존 키를 덮어쓰려다 OOM이 발생해도 기존 값은 유지됩니다.

`CONFIG SET maxmemory`로 제한을 낮춘 경우에도 즉시 LRU 제거를 수행하도록 구현했습니다. 일반 삭제 및 TTL 만료는 `evicted_keys`에 포함하지 않습니다.

```text
mini-redis> CONFIG SET maxmemory 30
OK
mini-redis> SET user:1 "Alice"
OK
mini-redis> SET user:2 "Bob"
OK
mini-redis> SET user:3 "Charlie"
OK
mini-redis> GET user:1
(nil)
mini-redis> INFO memory
used_memory:22
maxmemory:30
evicted_keys:1
mini-redis> KEYS
1. "user:2"
2. "user:3"
```

| 데이터 | 키 크기 | 값 크기 | 합계 |
| --- | ---: | ---: | ---: |
| user:1 / Alice | 6 B | 5 B | 11 B |
| user:2 / Bob | 6 B | 3 B | 9 B |
| user:3 / Charlie | 6 B | 7 B | 13 B |

총 33바이트에서 가장 오래 사용하지 않은 `user:1`의 11바이트를 제거하면 22바이트가 남습니다.

## 8. TTL 만료 관리

### 8.1. TTL (Time To Live)

`EXPIRE` 명령어를 실행하면 현재 시간에 지정된 초를 더하여 만료 시간을 계산합니다. 시스템 시계 변경의 영향을 피하기 위해 `time.monotonic()`을 사용합니다.

```python
entry.expire_at = time.monotonic() + seconds
self.expiry_heap.push((entry.expire_at, key))
```

각 명령어를 처리하기 전에 `_purge_expired()`를 호출하여 힙의 루트부터 만료된 항목을 정리합니다. 루트의 만료 시간이 현재 시간보다 크면 나머지 항목도 아직 만료되지 않았으므로 탐색을 종료합니다.

```text
mini-redis> SET A Apple
OK
mini-redis> TTL A
(integer) -1
mini-redis> EXPIRE A 10
(integer) 1
mini-redis> TTL A
(integer) 5

# 만료 시간 경과 후
mini-redis> GET A
(nil)
mini-redis> TTL A
(integer) -2
```

| TTL 반환값 | 의미 |
| --- | --- |
| -2 | 키가 존재하지 않거나 이미 만료됨 |
| -1 | 키는 존재하지만 만료 시간이 설정되지 않음 |
| 0 이상 | 남은 시간(초), 소수점 이하 버림 |

`EXPIRE`에 0 이하를 전달하면 해당 키를 즉시 삭제합니다. `SET`으로 기존 값을 덮어쓰면 TTL을 초기화합니다.

### 8.2. Lazy Deletion (지연 삭제)

만료 시간을 재설정할 때 힙 내부의 이전 항목을 탐색하여 즉시 삭제하는 대신 새 항목을 추가하고, 이전 항목은 루트에서 처리할 때 유효성을 검사합니다.

```text
현재 시간: 100

EXPIRE A 5  -> Heap: (105, A)
EXPIRE A 20 -> Heap: (105, A), (120, A)

Entry A의 실제 만료 시간: 120

시간 105: 이전 힙 항목만 제거
시간 120: 힙 항목 및 실제 Entry 삭제
```

힙에서 만료 항목을 꺼낸 뒤 해시맵에 키가 존재하는지, Entry의 현재 만료 시간과 힙의 만료 시간이 일치하는지 확인합니다. 삭제되거나 TTL이 초기화된 키의 오래된 힙 항목은 무시합니다.

### 8.3. 공통 삭제 로직

```mermaid
flowchart TD
    A[DEL 명령어] --> D[_delete_entry]
    B[LRU 자동 제거] --> D
    C[TTL 만료] --> D
    D --> E[메모리 사용량 차감]
    D --> F[LRU 노드 삭제]
    D --> G[해시맵 데이터 삭제]
```

공통 삭제 함수를 분리하여 삭제 원인과 관계없이 해시맵, LRU 리스트 및 메모리 사용량의 일관성을 유지합니다. TTL 힙의 이전 항목은 Lazy Deletion 방식으로 처리합니다.

## 9. 시간복잡도

`N`은 저장된 데이터 개수, `B`는 버킷 개수, `H`는 TTL 힙 항목 수, `K`는 키의 길이입니다.

| 자료구조 | 연산 | 시간복잡도 |
| --- | --- | --- |
| Doubly Linked List | 앞/뒤 삽입 및 삭제 | O(1) |
| Doubly Linked List | 참조를 알고 있는 노드 삭제/이동 | O(1) |
| Doubly Linked List | 값 기반 탐색 | O(N) |
| HashMap | 해시 계산 | O(K) |
| HashMap | put | 평균 분할 상환 O(1), 충돌 시 최악 O(N) |
| HashMap | get, remove, contains | 평균 O(1), 최악 O(N) |
| HashMap | keys | O(B + N) |
| HashMap | resize | O(B + N) |
| MinHeap | peek, size | O(1) |
| MinHeap | push | 분할 상환 O(log H) |
| MinHeap | pop | O(log H) |
| LRU | 사용 순서 갱신 | 평균 O(1) |
| TTL | 만료 정보 등록 | O(log H) |

해시맵의 평균 복잡도 및 재배치 비용은 키 길이가 일정하고 해시가 균등하게 분포한다고 가정한 값입니다. 힙 삽입의 배열 확장 비용은 분할 상환 기준입니다.

실제 명령어의 수행 시간에는 UTF-8 바이트 계산, 명령어 실행 전 만료 항목 정리 및 메모리 초과 시 여러 키를 삭제하는 비용이 추가될 수 있습니다.

## 10. 에러 처리

```text
mini-redis> GET
(error) ERR wrong number of arguments for 'GET' command

mini-redis> HELLO
(error) ERR unknown command 'HELLO'

mini-redis> CONFIG SET maxmemory abc
(error) ERR value is not an integer or out of range

mini-redis> CONFIG SET maxmemory -1
(error) ERR value is not an integer or out of range

mini-redis> CONFIG SET maxmemory 5
OK
mini-redis> SET A Apple
(error) OOM command not allowed when used_memory > 'maxmemory'

mini-redis> SET A "Apple
(error) ERR invalid input
```

정수 파싱에서는 64비트 부호 있는 정수 범위를 검사하며, 최대 메모리 설정에는 음수를 허용하지 않습니다. 잘못된 명령어나 인자 입력이 발생해도 REPL은 계속 실행됩니다.

## 11. 테스트

프로젝트 루트에서 각 테스트 모듈을 실행합니다.

```bash
python3 -m tests.test_linked_list
python3 -m tests.test_hash_map
python3 -m tests.test_min_heap
python3 -m tests.test_server
python3 -m tests.test_lru
python3 -m tests.test_memory
python3 -m tests.test_ttl
python3 -m tests.test_integration
```

| 테스트 | 검증 내용 |
| --- | --- |
| Linked List | 빈 리스트, 삽입/삭제, head/tail 갱신, 노드 이동 |
| HashMap | 해시 충돌, 덮어쓰기, 삭제, 버킷 확장 및 재배치 |
| MinHeap | 최소값 조회, 정렬 순서에 따른 제거, 중복 값, 튜플 비교 |
| Server | 기본 명령어 6개 |
| LRU | 조회/저장 시 순서 변경, 노드 삭제, 데이터 개수 일치 |
| Memory | UTF-8 바이트 계산, LRU 자동 제거, OOM, 메모리 제한 변경 |
| TTL | 만료 처리, TTL 초기화 및 재설정, 삭제 후 키 재생성 |
| Integration | TTL과 LRU의 동시 동작, 메모리 계산, OOM 시 기존 값 유지 |
| CLI 수동 검증 | 명령어 10개, 공백 포함 값, 대소문자, 오류 출력 및 종료 |

통합 테스트에서는 `unittest.mock.patch()`를 사용하여 `time.monotonic()`의 반환값을 변경합니다. 실제로 기다리지 않고도 만료 시점을 재현할 수 있습니다.

필수 기능 및 통합 테스트를 완료했습니다.

## 12. 한계점 및 개선 방향

- 실제 Redis 서버와 달리 네트워크 통신, 영속성, 동시성, 복잡한 데이터 타입을 지원하지 않습니다.
- 별도의 백그라운드 만료 작업이 없으므로 사용자가 명령어를 실행할 때 만료 데이터를 정리합니다.
- Lazy Deletion으로 인해 TTL 재설정 또는 삭제가 빈번하면 오래된 힙 항목이 일정 기간 누적될 수 있습니다. 힙 재구축이나 인덱스 기반 삭제로 개선할 수 있습니다.
- 메모리 제한은 키와 값의 UTF-8 바이트만 계산하므로 실제 프로세스 메모리 사용량과는 다릅니다.
- 직접 구현한 단순 해시 함수는 키 분포에 따라 충돌이 집중될 수 있습니다.

### 보너스 과제 (추후 구현)

- [ ] 동적 배열 직접 구현 및 기존 자료구조에 적용
- [ ] 스택, 큐, 덱 개념 문서화
- [ ] 이진 트리 및 전위/중위/후위/레벨 순회 구현
- [ ] 이진 탐색 트리(BST) 구현
- [ ] Pub/Sub 기능 구현

## 13. 학습 결과

이번 프로젝트를 통해 내장 자료형에 의존하지 않고 주요 자료구조를 직접 구현하며, 자료구조의 시간복잡도와 실제 서비스 기능의 연결 관계를 학습했습니다.

특히 해시맵의 빠른 키 조회와 이중 연결 리스트의 O(1) 노드 이동을 결합하면 효율적인 LRU 관리가 가능하고, 최소 힙을 이용하면 전체 키를 순회하지 않고도 가장 빠른 만료 시간을 확인할 수 있음을 구현과 테스트로 확인했습니다.

또한 메모리 사용량의 증감, 데이터 삭제 시 자료구조 간 일관성 유지, 예외 입력 처리 등 제한된 자원 환경에서 안정적으로 데이터를 관리하기 위한 설계 원리를 학습했습니다.
