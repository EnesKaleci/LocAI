"""Ephemeral activity metadata, confined to the application event loop."""
from collections import deque
from contextlib import asynccontextmanager, contextmanager
from time import monotonic

from core import lifecycle

running = {}
recent = deque(maxlen=8)


@contextmanager
def track(label):
    token = object()
    start = monotonic()
    running[token] = (label, start)
    result = "Tamamlandı"
    try:
        yield
    except BaseException:
        result = "Kesildi"
        raise
    finally:
        running.pop(token)
        recent.appendleft((label, monotonic() - start, result))


@asynccontextmanager
async def inference(key, label):
    with track(label):
        async with lifecycle.active(key):
            yield


def snapshot():
    now = monotonic()
    return [(label, now - start, "İşleniyor") for label, start in running.values()] + list(recent)
