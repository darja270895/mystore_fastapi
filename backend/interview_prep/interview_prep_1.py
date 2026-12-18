import inspect
from functools import wraps
from typing import Any, Callable
from datetime import datetime
import time

"""Ограничить количество вызовов API"""
class RateLimitPerSecondException(Exception):
    pass

map = {
    1: 10,
    2: 15,
    3: 3
}

_client_requests: dict[int, tuple[int, float]] = {} #client_id: (numb_requests, last_tim_eq)

def get_client_rate_limit(client_id: int) -> int | None:
    ''''Numb of queries in sec'''
    return map.get(client_id, None)


def reduce_calls(funct: Callable):
    @wraps(funct)
    def wrapper(client_id: int, **kwargs) -> int:
        # counter if second has expired
        # numb of requests performed
        start_time = time.time()
        client_limit: int | None = get_client_rate_limit(client_id)

        if client_id in _client_requests:
            # params for curr client
            numb_requests, last_time_exec = _client_requests[client_id]
            if (start_time - last_time_exec) >= 1.0 and numb_requests <= client_limit:
                _client_requests[client_id] = (numb_requests + 1, start_time)
                return funct(client_id, **kwargs)
            else:
                raise RateLimitPerSecondException(f'client {client_id} has exceed it\'s limit')
        else:
            _client_requests[client_id] = (1, start_time)
            return funct(client_id, **kwargs)
        _client_requests[client_id] += _client_requests.get(client_id, 1)
    return wrapper


@reduce_calls
def api(client_id: int, **kwargs: Any) -> int:
    return api_impl(client_id, **kwargs)

    return inner
