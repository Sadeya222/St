"""Central runtime configuration (env-driven, serverless-safe).

All knobs are environment variables so the same code runs identically on a
laptop, Docker, a VPS, and Vercel Functions.  Settings are read once at
import time — fine for serverless (one fresh process per cold start).

    STEGSTR_MAX_UPLOAD_MB     max request body we accept (default 10; Vercel's
                              platform caps function bodies at 4.5 MB anyway)
    STEGSTR_CORS_ORIGINS      comma-separated allowlist (empty = no CORS)
    STEGSTR_CORS_ALLOW_ALL    "1"/"true" -> allow all origins (dev/demo only)
    STEGSTR_DB                SQLite path (local) — see db.py for Upstash KV
    STEGSTR_DATA              carrier store dir (local) — see storage.py
    BLOB_READ_WRITE_TOKEN     Vercel Blob token -> blob carrier backend
    UPSTASH_REDIS_REST_URL    Upstash KV URL -> kv capsule-log backend
    UPSTASH_REDIS_REST_TOKEN  Upstash KV token
"""

from __future__ import annotations

import os


def _env_bool(name: str, default: bool = False) -> bool:
    return os.environ.get(name, "1" if default else "").lower() in ("1", "true", "yes")


class Settings:
    def __init__(self) -> None:
        self.max_upload_mb: int = max(1, int(os.environ.get("STEGSTR_MAX_UPLOAD_MB", "10")))
        self.cors_origins: str | None = os.environ.get("STEGSTR_CORS_ORIGINS") or None
        self.cors_allow_all: bool = _env_bool("STEGSTR_CORS_ALLOW_ALL")

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024


settings = Settings()
