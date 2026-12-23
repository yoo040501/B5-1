# Mini Redis

Python으로 구현한 CLI 기반 인메모리 키-값 저장소입니다. `SET A Apple`로 값을 넣고 `GET A`로 읽을 수 있습니다. 메모리가 부족하면 가장 오래 사용하지 않은 키를 제거하고, 만료 시각이 지난 키는 다음 명령을 처리할 때 정리합니다.

데이터 저장에는 직접 구현한 해시맵, 이중 연결 리스트, 최소 힙을 사용했습니다. 저장소를 구현할 때 Python의 `dict`, `set`, `collections`는 사용하지 않았습니다.

[실행 방법](#2-개발-환경-및-실행-방법) · [명령어](#4-지원-명령어) · [LRU와 메모리](#7-lru-및-메모리-관리) · [TTL](#8-ttl-만료-관리) · [테스트](#11-테스트) · [설계 확장과 한계](#12-설계-확장과-한계)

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
| Interface | CLI / REPL (명령을 읽고 실행한 뒤 결과를 출력하는 과정을 반복) |
| Storage | In-Memory |
| Dependencies | Python 표준 라이브러리만 사용 |
| Test | `assert`, `unittest.mock` |

프로젝트 루트 디렉터리에서 다음 명령어를 실행합니다.

```bash
python3 -m mini_redis
```

아래처럼 값을 입력하면 같은 세션에서 바로 조회할 수 있습니다.

```text
mini-redis> SET user:1 "Hello World"
OK
mini-redis> GET user:1
"Hello World"
mini-redis> exit
```

`exit`, `quit`, Ctrl+C, Ctrl+D로 프로그램을 종료할 수 있습니다. 종료하면 데이터가 사라집니다. 아래의 각 실행 예시는 별도 안내가 없으면 빈 저장소에서 시작합니다.

## 3. 프로젝트 구조

| 경로 | 역할 |
| --- | --- |
| `mini_redis/__main__.py` | 패키지 실행 진입점 |
| `mini_redis/cli.py` | 명령어 파싱, 인자 검증, 결과 출력 |
| `mini_redis/server.py` | 명령어 실행, LRU, TTL, 메모리 관리 |
| `mini_redis/entry.py` | 키, 값, 만료 시각, LRU 노드 참조 관리 |
| `mini_redis/structures/linked_list.py` | 이중 연결 리스트와 노드 |
| `mini_redis/structures/hash_map.py` | 해시 함수, 체이닝, 버킷 확장 |
| `mini_redis/structures/min_heap.py` | 배열 기반 최소 힙 |
| `tests/` | 자료구조별 테스트와 통합 테스트 |
| [STACK_QUEUE_DEQUE.md](STACK_QUEUE_DEQUE.md) | 스택, 큐, 덱의 동작 원리와 활용 |

## 4. 지원 명령어

| 명령어 | 설명 | 반환값 예시 |
| --- | --- | --- |
| `SET key value` | 데이터 저장 또는 덮어쓰기, LRU 갱신, 기존 TTL 초기화 | `OK` |
| `GET key` | 값 조회, 성공한 경우만 LRU 갱신 | `"value"`, `(nil)` |
| `DEL key` | 데이터 삭제 | `(integer) 1`, `(integer) 0` |
| `EXISTS key` | 키 존재 여부 확인 | `(integer) 1`, `(integer) 0` |
| `DBSIZE` | 현재 저장된 키 개수 조회 | `(integer) N` |
| `KEYS` | 전체 키 목록 조회 (패턴 매칭 미지원) | 키 목록, `(empty array)` |
| `CONFIG SET maxmemory bytes` | 최대 메모리 용량 설정 (0은 무제한) | `OK` |
| `INFO memory` | 메모리 사용량, 제한, 자동 제거 횟수 조회 | `used_memory:N` 등 |
| `EXPIRE key seconds` | 키의 만료 시간 설정 | `(integer) 1`, `(integer) 0` |
| `TTL key` | 키의 남은 유효기간 조회 | `(integer) N`, `-1`, `-2` |

명령어는 대소문자를 구분하지 않지만 키와 값은 구분합니다. `shlex.split()`을 사용하여 큰따옴표로 감싼 공백 포함 문자열도 처리합니다.

### 4.1. 저장과 덮어쓰기

같은 키에 다시 `SET`하면 값을 덮어쓰고 키 개수는 그대로 유지합니다. 기존 TTL은 사라지고 이 키가 가장 최근에 사용한 키가 됩니다. 명령어 `get`은 `GET`과 같지만 키 `A`와 `a`는 서로 다릅니다.

```text
mini-redis> SET A Apple
OK
mini-redis> SET A "Green Apple"
OK
mini-redis> get A
"Green Apple"
mini-redis> GET a
(nil)
mini-redis> DBSIZE
(integer) 1
```

### 4.2. 목록과 삭제

앞 예시에서 이어서 실행합니다. 삭제한 키를 다시 삭제하면 0을 반환합니다. `KEYS`의 출력 순서는 보장하지 않습니다.

```text
mini-redis> KEYS
1. "A"
mini-redis> DEL A
(integer) 1
mini-redis> DEL A
(integer) 0
mini-redis> EXISTS A
(integer) 0
mini-redis> DBSIZE
(integer) 0
mini-redis> KEYS
(empty array)
```

## 5. 전체 시스템 구조

`SET A Apple`에서 키는 `A`, 사용자가 저장한 값은 `Apple`입니다. `MiniRedis`는 값과 관리 정보를 `Entry` 한 개로 묶고 `storage.put("A", entry)`를 호출합니다. 해시맵이 키로 버킷을 선택하고 그 안에 `("A", entry)`를 저장합니다.

```mermaid
flowchart TD
    CLI["CLI에서 명령어 파싱"] --> S["MiniRedis"]
    S --> H["storage · 키로 검색"]
    S --> L["lru · 사용 순서"]
    S --> M["expiry_heap · 만료 시각 순서"]
    H --> E["Entry · 값과 만료 시각"]
    E -->|lru_node| N["A의 LRU 노드"]
    L --> N
    M -->|"만료 후보의 키로 조회"| H
```

```python
class Entry:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.expire_at = None
        self.lru_node = None
```

**하나의 키에 연결 리스트 노드가 두 개 생깁니다.** 버킷 안의 노드는 `(key, entry)`를 담아 같은 버킷의 키를 구분하고, 전체 LRU 목록의 노드는 `key`를 담아 사용 순서를 기록합니다. `Entry.lru_node`는 두 번째 노드를 가리킵니다. `EXPIRE`를 설정하면 힙에 `(expire_at, key)` 기록도 추가됩니다.

## 6. 핵심 자료구조

### 6.1. 이중 연결 리스트 (Doubly Linked List)

각 노드는 `prev`, `next`, `data`를 갖습니다. 리스트는 첫 노드 `head`, 마지막 노드 `tail`, 노드 수 `_size`를 관리합니다.

| 연산 | 시간복잡도 | 접근하는 위치 |
| --- | --- | --- |
| `insert_front`, `insert_back` | O(1) | 새 노드와 기존 첫 노드 또는 마지막 노드 |
| `remove_front`, `remove_back` | O(1) | `head` 또는 `tail`이 가리키는 노드 |
| `remove_node(node)` | O(1) | 전달받은 노드와 양옆 노드 |
| `move_to_front(node)` | O(1) | 전달받은 노드를 분리한 뒤 같은 노드를 맨 앞에 연결 |
| 값으로 노드 탐색 | 최악 O(N) | 일치하는 값이 나올 때까지 순회 |

삭제와 이동이 O(1)인 조건은 **해당 리스트에 속한 노드의 참조를 이미 가지고 있는 것**입니다. LRU에서는 `Entry.lru_node`가 그 역할을 합니다.

### 6.2. 해시맵 (HashMap)

버킷 배열과 이중 연결 리스트를 결합한 체이닝 방식의 해시맵입니다.

각 버킷은 독립적인 이중 연결 리스트입니다. 예를 들어 버킷이 8개면 `A`, `I`, `Q`는 모두 1번 버킷에 들어갑니다. 조회 시에는 버킷 안에서 키 문자열까지 비교합니다.

키를 해시 함수로 정수로 변환하고 현재 버킷 개수로 나눈 나머지를 인덱스로 사용합니다.

```python
def _hash(self, key):
    result = 0

    for char in key:
        result = (result * 31 + ord(char)) & 0xFFFFFFFF

    return result % self._capacity
```

문자 코드를 단순히 더하면 `AB`와 `BA`의 합이 같습니다. 앞에서 계산한 값에 31을 곱하면 문자 위치에 따라 가중치가 달라집니다. 예를 들어 버킷이 8개일 때 `AB`의 인덱스는 1, `BA`의 인덱스는 7입니다. `& 0xFFFFFFFF`는 누적값을 32비트로 제한합니다. 그래도 최종 인덱스는 하위 비트에 의존하므로 규칙적인 키가 한 버킷에 몰릴 수 있습니다.

**키가 다르면 새 노드를 연결하고, 키가 같으면 기존 노드를 갱신합니다.**

- `HashMap.put("A", 10)` 다음에 `put("I", 20)`을 호출하면 두 키가 같은 1번 버킷에 들어갑니다. 키가 달라 새 노드를 뒤에 붙이고 `size()`는 2가 됩니다.
- 다시 `put("A", 30)`을 호출하면 기존 A 노드의 `data`만 교체합니다. 노드와 키 개수는 그대로입니다. `MiniRedis.set()`에서 기존 키를 덮어쓸 때는 저장된 `Entry`의 내용을 직접 바꾸고 LRU 노드를 재사용합니다.

**로드 팩터**(`_size / _capacity`)는 전체 키 수를 빈 버킷까지 포함한 버킷 수로 나눈 값입니다. 초기 버킷은 8개입니다. 키가 6개면 `6 / 8 = 0.75`로 유지하다가 7번째 키를 넣으면 `7 / 8 = 0.875`로 0.75를 초과하므로 버킷 수를 2배인 16개로 늘립니다. 모든 키의 인덱스를 다시 계산해 새 버킷에 넣습니다.

| 키 | 문자 코드 | 확장 전 인덱스 (8개) | 확장 후 인덱스 (16개) |
| --- | ---: | ---: | ---: |
| `A` | 65 | 1 | 1 |
| `I` | 73 | 1 | 9 |
| `Q` | 81 | 1 | 1 |

확장 후 `I`는 분리되지만 `A`와 `Q`의 충돌은 남습니다. 재배치할 때는 새 버킷 노드를 만들고 기존 `Entry`를 그대로 넣으므로 LRU 순서도 유지됩니다. 키 길이가 일정하고 해시가 고르게 분포하면 조회와 삭제는 평균 O(1)이며, 충돌이 집중되면 최악 O(N)입니다.

### 6.3. 최소 힙 (Min Heap)

완전 이진 트리를 배열로 표현하고, 부모 노드의 값이 자식 노드의 값보다 작거나 같도록 유지합니다.

```mermaid
flowchart TD
    A["3"] --> B["5"]
    A --> C["8"]
    B --> D["12"]
    B --> E["10"]
    C --> F["15"]
    C --> G["20"]
```

위 트리를 위에서 아래로, 각 층에서 왼쪽부터 저장한 배열은 `[3, 5, 8, 12, 10, 15, 20]`입니다. 형제끼리는 순서가 정해지지 않아 12가 10보다 앞에 있어도 됩니다.

배열 인덱스로 부모와 자식의 위치를 계산합니다.

```python
parent = (index - 1) // 2
left = index * 2 + 1
right = index * 2 + 2
```

- `push()`는 배열 끝에 삽입한 뒤 `_heapify_up()`으로 부모와 비교합니다.
- `pop()`은 루트를 제거하고 마지막 요소를 루트로 이동한 뒤 `_heapify_down()`으로 더 작은 자식과 비교합니다.
- `peek()`는 루트의 최솟값을 O(1)에 확인합니다.

TTL 관리에서는 `(expire_at, key)` 형태의 튜플을 저장합니다. 만료 기록이 10만 개라도 루트의 만료 시각이 현재보다 뒤라면 **루트 한 건만 확인**하고 종료합니다. 이미 만료된 기록이 여러 건이면 해당 기록을 하나씩 꺼내야 합니다.

## 7. LRU 및 메모리 관리

### 7.1. LRU (Least Recently Used)

가장 오래 사용하지 않은 데이터를 먼저 제거하는 정책입니다. `head`는 가장 최근 사용한 데이터(MRU), `tail`은 가장 오래 사용하지 않은 데이터(LRU)를 가리킵니다.

해시맵은 `A`를 어느 버킷에서 찾을지 알지만, 마지막으로 읽은 키가 무엇인지는 기록하지 않습니다. LRU 리스트에 사용 순서를 따로 기록하면 제거할 키를 `tail.data`로 바로 가져올 수 있습니다.

| 명령 | LRU 순서 (맨 앞부터) | 지금 제거한다면 | 사용량 |
| --- | --- | --- | ---: |
| `SET A Apple` | A | A | 6 B |
| `SET B Banana` | B, A | A | 13 B |
| `SET C Cherry` | C, B, A | A | 20 B |
| `GET A` | A, C, B | B | 20 B |

`GET A` 하나로 다음 제거 대상이 A에서 B로 바뀝니다. 이때 A가 속한 해시 버킷의 순서는 그대로입니다.

| 명령 | 만료 정리 후 해시맵에서 하는 일 | LRU에서 하는 일 |
| --- | --- | --- |
| 성공한 `GET` | `storage.get(key)`로 `Entry` 조회 | `move_to_front(entry.lru_node)`로 기존 노드 이동 |
| 새 키에 `SET` | 키가 없으면 `Entry` 생성 | `insert_front(key)`의 반환값을 `entry.lru_node`에 보관한 뒤 `storage.put(key, entry)` 호출 |
| 기존 키에 `SET` | 기존 `Entry`의 값 변경, `expire_at` 초기화 | 기존 노드를 맨 앞으로 이동 |
| 실패한 `GET` | 조회 결과가 `None`이면 즉시 반환 | 순서 변경 없음 |

해시 조회는 평균 O(1), 노드 이동은 O(1)입니다. `EXISTS`, `KEYS`, `DBSIZE`, `EXPIRE`, `TTL`은 사용 순서를 갱신하지 않습니다. 삭제 시에는 해시맵과 LRU 리스트에서 모두 제거합니다.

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

세 번째 `SET`에서 크기를 더한 직후, 제거 전 사용량은 33 B입니다. 30 B를 초과해 `user:1`의 11 B를 빼면 22 B가 남고 `evicted_keys`가 1이 됩니다.

### 7.4. 저장된 상태에서 메모리 제한을 낮추면

새 세션에서 7.1절과 같은 순서로 값을 넣고 A를 조회합니다. 사용량은 20 B이고 LRU 순서는 앞에서부터 A, C, B입니다.

```text
mini-redis> SET A Apple
OK
mini-redis> SET B Banana
OK
mini-redis> SET C Cherry
OK
mini-redis> GET A
"Apple"
mini-redis> INFO memory
used_memory:20
maxmemory:0
evicted_keys:0
mini-redis> CONFIG SET maxmemory 6
OK
mini-redis> INFO memory
used_memory:6
maxmemory:6
evicted_keys:2
mini-redis> KEYS
1. "A"
```

`config_set_maxmemory()`는 새 제한을 설정한 직후 `_evict_if_needed()`를 호출합니다. 다음 `SET`까지 기다리지 않습니다.

| 단계 | 사용량 변화 | 남은 키 (맨 앞부터) | 누적 제거 수 |
| --- | ---: | --- | ---: |
| 6 B로 제한 | 20 B > 6 B | A, C, B | 0 |
| 마지막 노드 B 제거 | 20 − 7 = 13 B | A, C | 1 |
| 마지막 노드 C 제거 | 13 − 7 = 6 B | A | 2 |

사용량이 한도와 같아지면 반복을 멈춥니다. 이 상태에서 `SET A Banana`를 시도하면 단일 항목이 7 B이므로 OOM이 발생하고, `GET A`는 여전히 `"Apple"`을 반환합니다.

## 8. TTL 만료 관리

### 8.1. TTL (Time To Live)

`EXPIRE` 명령어를 실행하면 현재 시간에 지정된 초를 더하여 만료 시간을 계산합니다. 시스템 시계 변경의 영향을 피하기 위해 `time.monotonic()`을 사용합니다.

```python
entry.expire_at = time.monotonic() + seconds
self.expiry_heap.push((entry.expire_at, key))
```

`_purge_expired()`는 현재 시각을 한 번 읽고, 힙의 루트부터 그 시각까지 만료된 기록을 꺼냅니다. 별도 타이머가 없어도 다음 명령은 정리된 상태에서 실행됩니다.

아래는 `SET A Apple` 후 만료 시각을 설정하고 각 시점에 조회한 예시입니다. 시각은 `EXPIRE`를 실행한 순간을 기준으로 합니다.

| 경과 시간 | 입력 | 출력 | 이유 |
| --- | --- | --- | --- |
| 설정 전 | `TTL A` | `(integer) -1` | 키는 있고 만료 시각은 없음 |
| 0초 | `EXPIRE A 10` | `(integer) 1` | 10초 뒤 만료를 예약 |
| 4.2초 | `TTL A` | `(integer) 5` | 남은 5.8초의 소수점 이하를 버림 |
| 9.5초 | `TTL A` | `(integer) 0` | 남은 시간이 1초 미만이며 아직 유효 |
| 10초 | `GET A` | `(nil)` | 만료 시각에 도달해 조회 전에 삭제 |
| 10초 이후 | `TTL A` | `(integer) -2` | 만료되었거나 존재하지 않는 키 |
| 10초 이후 | `EXPIRE A 5` | `(integer) 0` | 없는 키에는 만료 시각을 설정할 수 없음 |

만료 후 첫 `GET A`에서 `_purge_expired()`가 만료 기록을 확인하고 `_delete_entry("A")`를 호출합니다. 해시맵과 LRU에서 A가 사라지고 사용량은 6 B 줄어듭니다. 이어서 `storage.get("A")`가 `None`을 반환하므로 `move_to_front()`는 실행되지 않습니다. CLI는 `None`을 `(nil)`로 표시합니다.

존재하는 키에 `EXPIRE A 0` 또는 음수 초를 지정하면 즉시 삭제하고 1을 반환합니다. 만료 전에 `SET A Pear`로 덮어쓰면 TTL이 초기화되어 `TTL A`가 -1을 반환합니다.

### 8.2. Lazy Deletion (지연 삭제)

TTL을 바꾸면 새 기록을 추가합니다. 이전 기록은 힙의 루트에 도착했을 때 실제 `Entry.expire_at`과 대조합니다.

| 시각 | 동작 | 처리 결과 |
| ---: | --- | --- |
| 100 | `EXPIRE A 5` | 힙에 `(105, A)`를 추가합니다. |
| 101 | `EXPIRE A 20` | `(121, A)`를 추가하고 현재 만료 시각을 121로 바꿉니다. |
| 105 | `GET A` | 105와 121이 다르므로 오래된 기록만 버리고 값을 반환합니다. |
| 121 | `GET A` | 만료 시각이 일치하므로 A를 삭제하고 `(nil)`을 반환합니다. |

`DEL`이나 LRU로 키가 이미 사라졌거나 `SET`으로 TTL이 초기화된 경우에도 이전 기록만 버립니다.

### 8.3. 공통 삭제 로직

```mermaid
flowchart TD
    A["DEL 명령어"] --> D["_delete_entry"]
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

| 종류 | 입력 | 출력 |
| --- | --- | --- |
| 알 수 없는 명령 | `HELLO` | `(error) ERR unknown command 'HELLO'` |
| 인자 부족 | `GET` | `(error) ERR wrong number of arguments for 'GET' command` |
| 인자 초과 | `TTL A B` | `(error) ERR wrong number of arguments for 'TTL' command` |
| 정수 변환 실패 | `EXPIRE A abc` | `(error) ERR value is not an integer or out of range` |
| 음수 메모리 제한 | `CONFIG SET maxmemory -1` | `(error) ERR value is not an integer or out of range` |
| 64비트 범위 초과 | `CONFIG SET maxmemory 9223372036854775808` | `(error) ERR value is not an integer or out of range` |
| 단일 항목이 5 B 한도 초과 | `SET A Apple` | `(error) OOM command not allowed when used_memory > 'maxmemory'` |
| 닫히지 않은 따옴표 | `SET A "Apple` | `(error) ERR invalid input` |

OOM 예시는 먼저 `CONFIG SET maxmemory 5`를 실행한 상태입니다. `A`와 `Apple`의 합이 6 B이므로 빈 저장소에서도 저장에 실패합니다. 오류가 발생해도 REPL은 다음 입력을 받습니다.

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
| MinHeap | 최솟값 조회, 정렬 순서에 따른 제거, 중복 값, 튜플 비교 |
| Server | 기본 명령어 6개 |
| LRU | 조회/저장 시 순서 변경, 노드 삭제, 데이터 개수 일치 |
| Memory | UTF-8 바이트 계산, LRU 자동 제거, OOM, 메모리 제한 변경 |
| TTL | 만료 처리, TTL 초기화 및 재설정, 삭제 후 키 재생성 |
| Integration | TTL과 LRU의 동시 동작, 메모리 계산, OOM 시 기존 값 유지 |
| CLI 수동 검증 | 명령어 10개, 공백 포함 값, 대소문자, 오류 출력 및 종료 |

통합 테스트에서는 `unittest.mock.patch()`를 사용하여 `time.monotonic()`의 반환값을 변경합니다. 실제로 기다리지 않고도 만료 시점을 재현할 수 있습니다.

필수 기능 및 통합 테스트를 완료했습니다.

## 12. 설계 확장과 한계

현재 프로그램은 단일 프로세스 CLI에서 LRU와 UTF-8 바이트 기준을 사용합니다. 아래에서는 이 구현을 기준으로 정책을 바꾸거나 규모를 키울 때 생기는 문제를 분석합니다. LFU, 샤딩, 오버헤드를 포함한 제한은 설계안입니다.

### 12.1. LRU를 LFU로 바꾸면 어떤 키가 사라질까?

LRU는 **마지막으로 사용한 시점**을, LFU(Least Frequently Used)는 **사용한 횟수**를 기준으로 제거 대상을 고릅니다. 예를 들어 한도가 4 B이면 키와 값이 각각 1 B인 항목 두 개를 저장할 수 있습니다. 새 키의 빈도는 1로 시작하고, 성공한 `GET`과 기존 키에 대한 성공한 `SET`은 빈도를 1씩 올린다고 가정합니다.

| 입력 | 최근 사용 순서 (맨 앞부터) | 누적 빈도 |
| --- | --- | --- |
| `SET A 1` | A | A 1회 |
| `GET A` 세 번 | A | A 4회 |
| `SET B 2` | B, A | A 4회, B 1회 |

여기서 `SET C 3`을 실행하면 6 B가 되어 한 키를 제거해야 합니다.

| 정책 | 제거되는 키 | 남는 키 | 선택 이유 |
| --- | --- | --- | --- |
| 현재 LRU | A | B, C | A를 마지막으로 사용한 시점이 B보다 앞섭니다. |
| 제안하는 LFU | B | A, C | B와 C가 1회로 동률입니다. 그중 더 오래된 B를 제거합니다. |

**빈도 카운터만 추가하면** 제거할 때마다 모든 키의 카운터를 비교해야 합니다. O(N) 탐색을 피하려면 사용 순서 리스트 하나를 **빈도별 이중 연결 리스트**로 나눌 수 있습니다.

| 변경 지점 | LFU 설계 |
| --- | --- |
| `Entry` | 사용 횟수 `freq`, 소속 빈도 그룹의 참조, 그룹 안의 노드 참조를 저장합니다. 값과 만료 시각은 유지합니다. |
| 빈도 그룹 | 비어 있지 않은 그룹을 빈도 오름차순으로 연결합니다. 첫 그룹이 항상 최소 빈도(`min_freq`)입니다. 각 그룹 안에서는 최근 사용한 키를 맨 앞에 둡니다. |
| 새 키 저장 | 빈도 1 그룹이 없으면 맨 앞에 만들고 새 키를 넣습니다. |
| 조회 및 덮어쓰기 | 빈도 `f` 그룹 바로 뒤에 `f + 1` 그룹이 없으면 만듭니다. 노드를 그 그룹의 맨 앞으로 옮기고 빈도와 그룹 참조를 갱신합니다. 조회 실패와 OOM은 빈도를 바꾸지 않습니다. |
| 메모리 초과 | 첫 그룹의 `tail`부터 꺼내 동률을 LRU로 처리합니다. 한도 이내가 될 때까지 반복하며 `evicted_keys`를 증가시킵니다. |
| 삭제 및 만료 | `_delete_entry()`에서 소속 그룹의 노드도 제거합니다. 이동이나 삭제로 비게 된 그룹은 즉시 분리합니다. `DEL`과 만료는 제거 횟수에 더하지 않습니다. |

그룹과 노드를 참조로 찾으므로 빈도 갱신과 제거 대상 선택은 각각 O(1)입니다. 대신 그룹과 참조가 메모리를 더 사용합니다. 과거에만 인기가 높았던 키가 계속 남는 문제는 일정 간격으로 빈도를 절반으로 줄이는 방식으로 완화할 수 있습니다. 이 경우 그룹 재편 비용도 고려해야 합니다.

### 12.2. 키 10만 개에서 발생하는 병목과 확장 전략

Python 3.12.16에서 빈 저장소에 `k00000`부터 `k99999`까지 순서대로 넣고 값을 모두 `x`로 지정했습니다. 메모리 제한은 0이며 최초 적재 시 TTL은 없습니다.

| 실제 확인한 항목 | 결과 | 해석 |
| --- | ---: | --- |
| 저장된 키 수 | 100,000개 | 키 6 B와 값 1 B를 한 쌍으로 저장 |
| `used_memory` | 700,000 B | 버킷과 객체 메모리는 제외 |
| 버킷 수 | 262,144개 | 98,305번째 삽입에서 131,072개의 두 배로 확장 |
| 비어 있지 않은 버킷 수 | 85,840개 | 이 중 14,160개에 키가 두 개씩 들어감 |
| 가장 긴 체인 | 2개 | 이 키 패턴에서 관찰한 값이며 다른 입력에서는 달라질 수 있음 |
| `KEYS` 결과 문자열 | 1,588,894 B | 번호, 따옴표, 줄바꿈 포함. 프롬프트와 `print()`의 마지막 줄바꿈은 제외 |

<details>
<summary>프로젝트 루트에서 같은 조건으로 확인하는 방법</summary>

```bash
python3 - <<'PY'
from mini_redis.cli import execute
from mini_redis.server import MiniRedis

db = MiniRedis()
for i in range(100_000):
    db.set(f"k{i:05d}", "x")
    if i in (98_303, 98_304):
        print(db.dbsize(), db.storage._capacity)

buckets = db.storage._buckets
print(db.dbsize(), db.used_memory, len(buckets))
print(sum(b.size() > 0 for b in buckets), sum(b.size() > 1 for b in buckets))
print(max(b.size() for b in buckets))
print(len(execute(db, ["KEYS"]).encode("utf-8")))
PY
```

</details>

**어떤 명령이 느려지는가?**

| 병목 지점 | 현재 코드에서 발생하는 비용 | 개선 방향 |
| --- | --- | --- |
| 해시 충돌과 확장 | 키가 한 버킷에 몰리면 비교가 늘어납니다. `_resize()`는 한 번의 `SET` 안에서 모든 키를 재배치하고 이전 배열과 새 배열을 동시에 보유합니다. | 예상 규모에 맞춰 초기 용량을 정하거나 명령마다 일부 버킷만 옮깁니다. 이전 중에는 두 배열을 모두 조회해야 합니다. |
| 만료 집중 | `_purge_expired()`가 한 번에 도래한 기록 M개를 처리합니다. 힙 크기가 H이면 꺼내는 비용은 최대 O(M log H)입니다. | 명령당 정리 건수를 제한하고 요청한 키의 만료 여부를 직접 확인합니다. 정확한 `DBSIZE`와 `KEYS`를 위해서는 남은 만료 항목까지 반영해야 합니다. |
| TTL 재설정 | 같은 키에 `EXPIRE`를 반복하면 오래된 기록 때문에 H가 실제 키 수보다 커질 수 있습니다. | 유효한 TTL 수에 비해 힙이 지나치게 커지면 현재 만료 기록만 모아 힙을 재구축합니다. |
| 여러 키 제거 | 큰 값을 넣거나 한도를 낮추면 `_evict_if_needed()`가 여러 번 삭제합니다. 삭제할 때마다 문자열을 UTF-8로 다시 인코딩합니다. | `Entry`에 바이트 수를 저장해 덮어쓰기와 삭제 시 재사용합니다. 한도를 맞추기 위한 삭제 횟수 자체는 남습니다. |
| 전체 조회와 입출력(I/O) | `KEYS`는 모든 버킷과 노드를 순회하고 목록과 출력 문자열을 만듭니다. CLI는 출력이 끝나야 다음 명령을 읽습니다. | 일부 키씩 조회하는 커서 방식과 묶음 출력을 고려합니다. 자료구조 연산, 문자열 생성, 터미널 출력 시간을 나눠 측정합니다. |

**만료가 한꺼번에 몰리는 경우**도 확인했습니다. 10만 키의 만료 시각을 모두 105초로 맞추고 테스트용 시계를 사용했습니다. 104초의 `GET k00000`은 힙의 루트만 확인하고 `"x"`를 반환했습니다. 105초의 첫 `GET`은 기록 10만 건을 모두 꺼낸 뒤 `(nil)`을 반환했습니다. 이후 해시맵, LRU, 힙의 크기와 `used_memory`, `evicted_keys`는 모두 0이었습니다. 키 하나를 읽는 명령도 만료 데이터가 많으면 오래 걸릴 수 있습니다.

<details>
<summary>위 적재 코드의 마지막 PY 앞에 추가해 만료 실험 재현하기</summary>

```python
from unittest.mock import patch

with patch("mini_redis.server.time.monotonic", new=lambda: 100.0):
    for i in range(100_000):
        db.expire(f"k{i:05d}", 5)

with patch("mini_redis.server.time.monotonic", new=lambda: 104.0):
    assert execute(db, ["GET", "k00000"]) == '"x"'
    assert db.expiry_heap.size() == 100_000

with patch("mini_redis.server.time.monotonic", new=lambda: 105.0):
    assert execute(db, ["GET", "k00000"]) == "(nil)"
    assert db.storage.size() == db.lru.size() == db.expiry_heap.size() == 0
    assert db.used_memory == db.evicted_keys == 0
```

</details>

**샤딩**은 키를 여러 저장소로 나누는 방법입니다. 각 저장소를 샤드라고 합니다. 키를 나누고 작업을 **병렬화**하려면 먼저 해시값을 계산하는 부분과 버킷 인덱스를 계산하는 부분을 분리합니다. 예를 들어 4개 샤드에서는 버킷 수로 나누기 전의 해시값으로 `hash32(key) % 4`를 계산해 담당 프로세스를 정합니다. 샤드 내부에서 버킷도 같은 하위 비트로 고르면 버킷의 4분의 1만 사용하게 되므로, 내부 인덱스에는 샤드 선택에 쓴 두 비트를 제외한 값을 사용합니다.

- 샤드마다 독립적인 해시맵, LRU, TTL 힙을 두고 다른 샤드의 작업을 병렬 처리합니다. 같은 키의 명령은 순서대로 실행합니다. 인기 키 하나로 요청이 몰리면 해당 샤드가 계속 병목이 됩니다.
- 전체 `DBSIZE`는 각 샤드의 개수를 합산하고 `KEYS`는 결과를 모아야 합니다. 프로세스 간 통신과 최종 출력 비용도 남습니다. 현재 CLI처럼 한 건씩 응답을 기다리면 병렬화 효과가 제한됩니다.
- 샤드마다 한도를 따로 두면 다른 샤드에 여유가 있어도 제거가 발생할 수 있습니다. 전역 LRU를 유지하려면 샤드별 제거 후보의 최종 사용 시각과 전체 사용량을 비교하는 조정 과정이 필요합니다.

### 12.3. 메모리 오버헤드를 포함하면 결과가 어떻게 달라질까?

현재 `used_memory`는 **키와 값의 UTF-8 바이트 합계**입니다. 실제로는 `Entry`, 문자열 객체, 버킷 배열과 빈 리스트, 해시맵 노드, LRU 노드, TTL 힙과 튜플도 공간을 차지합니다. 같은 700,000 B라도 작은 키 10만 개를 저장하면 큰 항목 하나보다 관리할 노드가 많습니다.

7.3절과 똑같은 순서로 데이터를 저장하되, 항목당 8 B를 추가하는 모델을 가정합니다. 8 B는 계산을 보여주기 위한 가정이며 실제 Python 객체 크기는 환경에 따라 다릅니다.

| 계산 기준 | 한도 | Alice, Bob, Charlie의 항목별 크기 | 제거 과정 | 최종 사용량 | `evicted_keys` |
| --- | ---: | --- | --- | ---: | ---: |
| 과제 공식 | 30 B | 11, 9, 13 B | 33 B에서 `user:1` 제거 | 22 B | 1 |
| 항목당 8 B 추가 | 30 B | 19, 17, 21 B | 36 B에서 `user:1` 제거, 다음 삽입 후 38 B에서 `user:2` 제거 | 21 B | 2 |
| 같은 두 항목을 보관하도록 한도 보정 | 46 B | 19, 17, 21 B | 57 B에서 `user:1` 제거 | 38 B | 1 |

최종 두 항목을 기준으로 한도를 `30 + 2 × 8 = 46 B`로 보정하면 두 정책에서 Bob과 Charlie가 남습니다. 보정 모델의 38 B에서 관리 비용 16 B를 빼면 원래 사용량 22 B와 일치합니다. 항목 수나 버킷 수가 달라지면 필요한 보정량도 달라집니다. 이 보정식이 모든 입력에서 같은 제거 결과를 보장하지는 않습니다.

**코드와 테스트에 미치는 영향**

1. **계산 기준 분리** — 기존 `used_memory`와 `maxmemory`는 과제 공식으로 유지합니다. 관리 비용은 별도 지표 `estimated_overhead`로 추정하고, 두 값을 합친 `estimated_total`을 추가로 관찰할 수 있습니다.
2. **비용 갱신** — `_entry_size()`에서 항목별 비용을 계산하고 삽입·덮어쓰기·삭제 때 반영합니다. 버킷 배열은 리사이즈할 때, TTL 기록은 힙에 넣거나 실제로 꺼낼 때 갱신합니다. 지연 삭제 때문에 키가 없어져도 힙 기록은 남을 수 있습니다. 같은 문자열을 여러 곳에서 참조하면 객체 본체는 한 번만 계산합니다.
3. **한도 적용과 보정** — 실제 제한 기준까지 바꾼다면 단일 항목 OOM 판정, `_evict_if_needed()`, `INFO memory`에 같은 기준을 적용해야 합니다. 빈 저장소의 고정 비용은 별도로 측정해 한도에 반영하고, 제거할 키가 없을 때는 반복을 중단해야 합니다. 추정치는 같은 Python 환경에서 빈 저장소와 적재 후의 메모리 차이를 비교해 보정합니다.
4. **채점 영향** — 한도가 6 B이면 과제 공식에서 `SET A Apple`은 정확히 6 B라 성공합니다. 8 B를 추가하면 14 B라 OOM이 됩니다. 위 30 B 예시에서는 남는 키, `used_memory`, `evicted_keys`까지 달라집니다. 따라서 기본 모드는 과제의 기대값을 유지하고, 확장 모델을 구현한다면 별도 테스트로 검증합니다.

### 12.4. 구현 범위와 보너스 과제

네트워크 통신, 데이터 영속성, 동시성, 복잡한 Redis 자료형은 구현 범위에서 제외했습니다.

- [ ] 동적 배열 직접 구현 및 기존 자료구조에 적용
- [x] 스택, 큐, 덱 개념 문서화
- [ ] 이진 트리 및 전위/중위/후위/레벨 순회 구현
- [ ] 이진 탐색 트리(BST) 구현
- [ ] Pub/Sub 기능 구현

## 13. 학습 결과

이번 프로젝트를 통해 주요 자료구조를 직접 구현하며, 자료구조의 시간복잡도와 실제 서비스 기능의 연결 관계를 학습했습니다.

특히 해시맵의 빠른 키 조회와 이중 연결 리스트의 O(1) 노드 이동을 결합하면 효율적인 LRU 관리가 가능하고, 최소 힙을 이용하면 전체 키를 순회하지 않고도 가장 빠른 만료 시간을 확인할 수 있음을 구현과 테스트로 확인했습니다.

또한 메모리 사용량의 증감, 데이터 삭제 시 자료구조 간 일관성 유지, 예외 입력 처리 등 제한된 자원 환경에서 안정적으로 데이터를 관리하기 위한 설계 원리를 학습했습니다.
