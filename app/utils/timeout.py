from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
from dataclasses import dataclass
from typing import Callable, Generic, TypeVar


T = TypeVar("T")


@dataclass
class TimeoutResult(Generic[T]):
    value: T
    timed_out: bool
    degraded: bool


def run_with_timeout(
    fn: Callable[[], T],
    *,
    timeout_seconds: int,
    fallback_factory: Callable[[], T],
    force_timeout: bool = False,
) -> TimeoutResult[T]:
    if force_timeout:
        return TimeoutResult(value=fallback_factory(), timed_out=True, degraded=True)

    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(fn)
        try:
            value = future.result(timeout=timeout_seconds)
            return TimeoutResult(value=value, timed_out=False, degraded=False)
        except FutureTimeoutError:
            return TimeoutResult(value=fallback_factory(), timed_out=True, degraded=True)
