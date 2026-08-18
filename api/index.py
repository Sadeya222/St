"""Vercel serverless entrypoint (Python ASGI) — backend repo.

Vercel imports this module and looks for an ASGI ``app`` (the Stegstr
FastAPI app).  Every request — `/api/*`, `/docs`, `/openapi.json` — lands
here.  There is no static content in this repo: the frontend lives in its
own repo and talks to this API via CORS (enable it with the env vars
below).

Required env vars for durable serverless state (the function filesystem is
ephemeral):

    BLOB_READ_WRITE_TOKEN     Vercel Blob  -> carrier store
    UPSTASH_REDIS_REST_URL    Upstash KV  -> capsule log / contacts
    UPSTASH_REDIS_REST_TOKEN  (same)

Optional:
    STEGSTR_CORS_ORIGINS      comma-separated frontend origins
    STEGSTR_CORS_ALLOW_ALL    1|true -> allow any origin (demo only)
    STEGSTR_MAX_UPLOAD_MB     request body cap (default 10; Vercel caps 4.5)

See README.md in this repo for the full deploy walkthrough.
"""

from stegstr.api import app
