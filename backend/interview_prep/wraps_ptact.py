from functools import wraps
from typing import Any
from time import monotonic
import time

from cli.cmdoptions import retries


# RateLimitPerSecondException
# per sec
def api_impl():
    ...


class RateLimitPerSecondException(Exception):
    """Raised when a client exceeds their allowed requests per second."""

    def __init__(self, client_id: int, limit: int):
        self.client_id = client_id
        self.limit = limit
        super().__init__(
            f"Rate limit exceeded for client {client_id} (max {limit} req/sec)"
        )


CLIENT_TARIFFS: dict[int, int] = {
    1: 10,  # Free tier: 20 req/sec
    2: 5,  # Basic tier: 5 req/sec
    3: 100,  # Pro tier: 100 req/sec
}
DEFAULT_LIMIT = 1


def get_client_rate_limit(client_id: int) -> int:
    """Fetches the per-second request limit for a given client_id."""
    return CLIENT_TARIFFS.get(client_id, DEFAULT_LIMIT)


__client_summary: dict[int, tuple[int, float]] = {}  # client: [numb_qrs, last_exec_time]


def rate_limit(funct):
    @wraps(funct)
    def wrapper(client_id: int, **kwargs):
        client_qry_limit = get_client_rate_limit(client_id)
        current_tms = time.time()
        client_qrs, start_exec_time = __client_summary.get(client_id, (0, 0.0))
        if current_tms - start_exec_time < 1.0 and client_qrs + 1 > client_qry_limit or client_qry_limit <= 0:
            raise RateLimitPerSecondException(client_id=client_id, limit=client_qry_limit)
        if client_id not in __client_summary or current_tms - start_exec_time >= 1.0:
            __client_summary[client_id] = (1, current_tms)
        else:
            __client_summary[client_id] = (client_qrs + 1, start_exec_time)

        return funct(client_id, **kwargs)

    return wrapper


@rate_limit
def t_api(client_id: int, **kwargs: Any) -> int:
    return 200


if __name__ == "__main__":
    # Client 1 has a limit of 2 req/sec
    print(t_api(client_id=1))  # 200 (request 1)
    print(t_api(client_id=1))  # 200 (request 2)

    try:
        print(t_api(client_id=1))  # Raises RateLimitPerSecondException (request 3)
    except RateLimitPerSecondException as e:
        print(f"Blocked: {e}")

    time.sleep(1.0)
    print(t_api(client_id=1))  # 200 (new 1-second window)




