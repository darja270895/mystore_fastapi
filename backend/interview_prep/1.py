from typing import Any, NamedTuple
from functools import wraps
import time

def api_impl(*args, **kwargs):
    ...
class RateLimitPerSecondException(Exception):
    ...
def get_client_rate_limit(client_id) -> int:
    map = {
        1: 10,
        2: 15,
        3: 1,
        4: 3
    }
    return map[client_id]


type ClientId = int
class RateElements(NamedTuple):
    client_calls: int
    last_call_time: float

__client_rate: dict[ClientId, RateElements] = {}

def req_limit(funct):
    @wraps(funct)
    def wrapper(client_id, **kwargs):
        limit: int = get_client_rate_limit(client_id) or 1
        current_time: time = time.time()
        if client_id in __client_rate:
            numb_req, last_call = __client_rate.get(client_id, (0, 0.0))
            if current_time - last_call <= 1 and numb_req + 1 > limit:
                raise RateLimitPerSecondException()
            else:
                __client_rate[client_id] = (numb_req+1, current_time)
        else:
            __client_rate[client_id] = (1, current_time)
        return funct(client_id, **kwargs)

    return wrapper


@req_limit
def api(client_id: int, **kwargs:Any) -> int:
    return 200



# use_api()
if __name__ == "__main__":
    # Client 1 has a limit of 2 req/sec
    print(api(client_id=1))  # 200 (request 1)
    print(api(client_id=1))  # 200 (request 2)

    try:
        print(api(client_id=1))  # Raises RateLimitPerSecondException (request 3)
    except RateLimitPerSecondException as e:
        print(f"Blocked: {e}")

    time.sleep(1.0)
    print(api(client_id=1))  # 200 (new 1-second window)

