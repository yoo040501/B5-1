import shlex
from unittest.mock import patch

from mini_redis.server import MiniRedis
from mini_redis.cli import execute

redis = MiniRedis()


def command(line):
    return execute(redis, shlex.split(line))


# LRU와 TTL 통합 테스트
with patch("mini_redis.server.time.monotonic") as clock:
    clock.return_value = 100

    assert command("CONFIG SET maxmemory 20") == "OK"

    command("SET A Apple")
    command("SET B Banana")
    command("SET C Cherry")

    assert redis.used_memory == 20

    # A에 만료 시간 설정
    assert command("EXPIRE A 5") == "(integer) 1"

    # 시간 경과
    clock.return_value = 106

    # 만료된 A를 먼저 삭제한 후 D 저장
    assert command("SET D Melon") == "OK"

    assert command("GET A") == "(nil)"
    assert redis.used_memory == 20

    # TTL 만료는 LRU 자동 제거로 계산하지 않음
    assert redis.evicted_keys == 0

    # B를 최근 사용 데이터로 변경
    command("GET B")

    # C가 LRU에 의해 제거되어야 함
    command("SET E Grape")

    assert command("GET C") == "(nil)"
    assert redis.evicted_keys == 1
    assert redis.used_memory == 19

    # 단일 엔트리 OOM 및 기존 데이터 유지
    result = command("SET B " + "X" * 30)

    assert result.startswith("(error) OOM")
    assert command("GET B") == '"Banana"'

    # 자료구조 간 데이터 개수 일치
    assert redis.storage.size() == redis.lru.size()

print("All integration tests passed!")