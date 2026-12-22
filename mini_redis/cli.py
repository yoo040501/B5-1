import shlex
from .server import MiniRedis


def run():
    """하나의 저장소를 유지하면서 종료 요청이 들어올 때까지 명령을 읽고 실행 결과를 출력한다."""
    redis = MiniRedis()

    while True:
        try:
            line = input("mini-redis> ")

            if not line.strip():
                continue

            if line.strip().lower() in ("exit", "quit"):
                break

            # 따옴표 안의 공백은 하나의 인자에 포함한다.
            tokens = shlex.split(line)

            if not tokens:
                continue

            result = execute(redis, tokens)
            print(result)

        except ValueError:
            print("(error) ERR invalid input")

        except (KeyboardInterrupt, EOFError):
            print()
            break


def execute(redis, tokens):
    """파싱된 명령과 인자를 검증하고 실행 결과를 Redis 형식의 문자열로 반환한다."""
    # 키와 값의 대소문자는 사용자가 입력한 그대로 보존한다.
    cmd = tokens[0].upper()
    args = tokens[1:]

    if cmd == "SET":
        if len(args) != 2:
            return _wrong_args(cmd)

        return redis.set(args[0], args[1])

    elif cmd == "GET":
        if len(args) != 1:
            return _wrong_args(cmd)

        result = redis.get(args[0])

        if result is None:
            return "(nil)"

        return f'"{result}"'

    elif cmd == "DEL":
        if len(args) != 1:
            return _wrong_args(cmd)

        return f"(integer) {redis.delete(args[0])}"

    elif cmd == "EXISTS":
        if len(args) != 1:
            return _wrong_args(cmd)

        return f"(integer) {redis.exists(args[0])}"

    elif cmd == "DBSIZE":
        if len(args) != 0:
            return _wrong_args(cmd)

        return f"(integer) {redis.dbsize()}"

    elif cmd == "KEYS":
        if len(args) != 0:
            return _wrong_args(cmd)

        keys = redis.keys()

        if not keys:
            return "(empty array)"

        return "\n".join(
            f'{i}. "{key}"'
            for i, key in enumerate(keys, 1)
        )

    elif cmd == "CONFIG":
        if len(args) != 3:
            return _wrong_args(cmd)

        if args[0].upper() != "SET":
            return "(error) ERR unsupported CONFIG subcommand"

        if args[1].lower() != "maxmemory":
            return "(error) ERR unsupported CONFIG parameter"

        size = _parse_int(args[2])

        if size is None or size < 0:
            return _integer_error()

        return redis.config_set_maxmemory(size)
    elif cmd == "INFO":
        if len(args) != 1:
            return _wrong_args(cmd)

        if args[0].lower() != "memory":
            return "(error) ERR unsupported INFO section"

        return redis.info_memory()
    elif cmd == "EXPIRE":
        if len(args) != 2:
            return _wrong_args(cmd)

        seconds = _parse_int(args[1])

        if seconds is None:
            return _integer_error()

        return f"(integer) {redis.expire(args[0], seconds)}"
    elif cmd == "TTL":
        if len(args) != 1:
            return _wrong_args(cmd)

        return f"(integer) {redis.ttl(args[0])}"
    else:
        return f"(error) ERR unknown command '{cmd}'"


def _wrong_args(cmd):
    return (
        f"(error) ERR wrong number of arguments "
        f"for '{cmd}' command"
    )


def _parse_int(value):
    """부호 있는 64비트 정수로 변환하고, 변환에 실패하거나 범위를 벗어나면 None을 반환한다."""
    try:
        number = int(value)

        if not -(2**63) <= number <= 2**63 - 1:
            return None

        return number

    except ValueError:
        return None

def _integer_error():
    return "(error) ERR value is not an integer or out of range"