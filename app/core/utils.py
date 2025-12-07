import logging
import time

# Use uvicorn's error logger so messages share the same handler/format as the app logs.
logger = logging.getLogger("uvicorn.error")
logger.setLevel(logging.INFO)


class Timer:
    def __init__(self):
        self.start = time.perf_counter()

    def mark(self, label: str):
        now = time.perf_counter()
        time_elapsed = now - self.start
        logger.info(f"[Profiler:] {label}: {time_elapsed:.3f}")
        self.start = now
