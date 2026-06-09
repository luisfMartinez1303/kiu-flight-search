"""Business rules constants."""
from datetime import timedelta

MAX_SEGMENTS: int = 2
MAX_TOTAL_DURATION: timedelta = timedelta(hours=24)
MAX_CONNECTION_TIME: timedelta = timedelta(hours=4)
