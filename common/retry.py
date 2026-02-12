import time
from functools import wraps
from typing import Callable, Type, Tuple, TypeVar
from common.exceptions import StockPredictionError

F = TypeVar('F', bound=Callable)

def retry(
    max_attempts: int = 3,
    backoff_multiplier: float = 2.0,
    initial_delay: float = 1.0,
    max_delay: float = 60.0,
    exceptions: Tuple[Type[Exception], ...] = (Exception,)
) -> Callable[[F], F]:
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args, **kwargs):
            delay = initial_delay
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        time.sleep(min(delay, max_delay))
                        delay *= backoff_multiplier
            
            raise last_exception
        
        return wrapper
    return decorator
