"""Rate limiter setup — protects Gemini free-tier quota in production."""
from slowapi import Limiter
from slowapi.util import get_remote_address

# Per-IP rate limiter. In-memory by default (resets on restart) — fine for
# free-tier deploys. For multi-instance setups, swap to Redis storage.
limiter = Limiter(key_func=get_remote_address)
