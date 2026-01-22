import time
import functools
import logging
from datetime import datetime, timedelta
from fastapi import Request

# 1. CUSTOM DECORATOR: Logging execution time
# This satisfies the requirement to use a custom decorator.
def log_execution_time(func):
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        result = await func(*args, **kwargs)
        process_time = time.time() - start_time
        logging.info(f"Function '{func.__name__}' executed in {process_time:.4f} seconds")
        return result
    return wrapper

# 2. GENERATOR: Time Slot Generator
# This satisfies the requirement to use a generator for data operations.
def time_slot_generator(start_time: datetime, end_time: datetime, interval_minutes: int):
    """Yields time slots between start and end times."""
    current = start_time
    while current < end_time:
        yield current
        current += timedelta(minutes=interval_minutes)