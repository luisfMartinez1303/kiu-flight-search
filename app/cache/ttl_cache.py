import time
from typing import Generic, TypeVar

T = TypeVar("T")


class TTLCache(Generic[T]):
    """Stores a single value with an expiry time.

    Input:
        ttl_seconds: Seconds before the cached value expires.
    """

    def __init__(self, ttl_seconds: int) -> None:
        self._ttl = ttl_seconds
        self._value: T | None = None
        self._expires_at: float = 0.0

    def get(self) -> T | None:
        """Returns the cached value if still valid, otherwise None.

        Output:
            Cached value or None if expired / not set.
        """
        if self._value is not None and time.monotonic() < self._expires_at:
            return self._value
        return None

    def set(self, value: T) -> None:
        """Stores a value and resets the expiry timer.

        Input:
            value: Value to cache.
        """
        self._value = value
        self._expires_at = time.monotonic() + self._ttl
