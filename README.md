# Stegstr backend — production deployment repo (Vercel)

Hides encrypted messages inside ordinary photos in a way that survives
WhatsApp / Instagram / Telegram re-compression, and syncs delivery state
over Nostr. This repo is the **backend only** (serverless API); the web UI
lives in the companion frontend repo.

## What's in this repo

```
api/index.py        Vercel serverless entrypoint (ASGI app)
stegstr/            the Stegstr package (engine, crypto, nostr, storage, api)
vercel.json         function config (300s max duration, 2 GB memory)
requirements.txt    pinned runtime dependencies
.python-version     Python 3.12
```

Endpoints (auto-documented at `/docs` once deployed):

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/encode` | embed a message into an uploaded image → `carrier_id` |
| GET | `/api/carrier/{id}` | download a carrier (302 to blob URL in serverless) |
| POST | `/api/decode` | recover a message (upload or `carrier_id`, optional key) |
| POST | `/api/send` | publish a Nostr capsule for a carrier |
| GET | `/api/status/{uuid}` | capsule state machine (sent→delivered→decoded) |
| GET | `/api/capacity`, `/api/capsules`, `/api/health` | utils / ops |

## Deploy to Vercel (backend)

1. Push this folder to a new GitHub repo (files at the repo root).
2. In Vercel: **Add New → Project → Import** that repo. Framework preset:
   **Other**. No build command, no output directory.
3. Create the storage and copy the env vars into
   Project → Settings → Environment Variables:
   - **Vercel Blob**: Storage tab → Create → Blob →
     `BLOB_READ_WRITE_TOKEN`
   - **Upstash KV**: add the Upstash integration (or create a DB at
     upstash.com) → `UPSTASH_REDIS_REST_URL` + `UPSTASH_REDIS_REST_TOKEN`
   - **CORS** (required for the separate frontend): add
     `STEGSTR_CORS_ORIGINS` = the frontend's URL, e.g.
     `https://stegstr-frontend.vercel.app` (comma-separated for more).
4. Deploy. Verify:
   - `https://<your-backend>.vercel.app/api/health`
     → `{"ok":true,"service":"stegstr","storage":"blob","capsule_log":"upstash-kv",...}`
   - `/docs` shows the OpenAPI UI.

> Without Blob/Upstash the API still deploys, but carriers and the capsule
> log live in ephemeral function storage and will be lost between cold
> starts — always configure both for production.

## Run locally (same code path)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn api.index:app --reload --port 8000
# or, with the CLI installed: stegstr serve
```

## Env vars

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `BLOB_READ_WRITE_TOKEN` | prod | — | carrier store (Vercel Blob) |
| `UPSTASH_REDIS_REST_URL` | prod | — | capsule log (Upstash KV) |
| `UPSTASH_REDIS_REST_TOKEN` | prod | — | capsule log (Upstash KV) |
| `STEGSTR_CORS_ORIGINS` | split frontend | none | allowlisted frontend origins |
| `STEGSTR_CORS_ALLOW_ALL` | demo only | off | allow any origin |
| `STEGSTR_MAX_UPLOAD_MB` | no | 10 | request body cap (Vercel platform caps at 4.5 MB) |
| `STEGSTR_DB` / `STEGSTR_DATA` | local only | `~/.stegstr/*` | SQLite + carrier dir |

## Security notes

- The API has no authentication layer: anyone with the URL can call it.
  Content is protected by NIP-44 (receiver-keyed), but treat the deployed
  URL as public; use Vercel Access/Protection or a proxy for anything
  sensitive.
- nsec values are accepted only in request bodies and are never stored.
- Responses include security headers (`X-Content-Type-Options`,
  `X-Frame-Options`, `Referrer-Policy`) and an `X-Request-Id`; unhandled
  exceptions return `500 {"detail":"internal server error"}` without stack
  traces.

## Tests

The full test suite (74 tests) lives in the monorepo; this folder is the
deployment artifact. Regenerate `stegstr/` from the monorepo with
`python scripts/make_deploy_zips.py` (also produces the distributable zips).
