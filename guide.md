# Vercel Deployment Guide for Stegstr

This project is a Python backend for Stegstr and is designed to run on Vercel as a serverless API. The README in this repo describes the required setup for production deployment.

## What this project needs

This repo is the backend only. It includes:

- the Vercel entry point: `api/index.py`
- the app package under `stegstr/`
- Vercel config in `vercel.json`
- required Python dependencies in `requirements.txt`

The app exposes API routes such as:

- `POST /api/encode`
- `GET /api/carrier/{id}`
- `POST /api/decode`
- `POST /api/send`
- `GET /api/status/{uuid}`
- `GET /api/health`

## Before deploying

1. Push this project to a GitHub repository.
2. Make sure the repo root contains the files needed by Vercel, including:
   - `api/index.py`
   - `vercel.json`
   - `requirements.txt`
   - `stegstr/`

## Deploy to Vercel

### 1) Import the project in Vercel

- Open Vercel.
- Click Add New → Project.
- Import the GitHub repository for this project.
- In the project settings, choose:
  - Framework Preset: `Other`
  - Build Command: leave empty
  - Output Directory: leave empty

### 2) Confirm the config file

This repo already includes a Vercel config in `vercel.json`:

- the serverless Python function is configured in `api/index.py`
- maximum function duration is set to 300 seconds
- memory is set to 2048 MB
- docs routes are rewritten to the API app

This means the app is ready for Vercel without extra build steps.

### 3) Add required environment variables

Go to your Vercel project → Settings → Environment Variables.

Add these values:

#### Required for production use

- `BLOB_READ_WRITE_TOKEN`
  - create a Vercel Blob store and copy the token here
- `UPSTASH_REDIS_REST_URL`
  - from your Upstash Redis instance
- `UPSTASH_REDIS_REST_TOKEN`
  - from your Upstash Redis instance

#### Optional but useful

- `STEGSTR_CORS_ORIGINS`
  - add the frontend URL if you have a separate frontend app
  - example: `https://stegstr-frontend.vercel.app`
  - if multiple origins are needed, use a comma-separated list
- `STEGSTR_CORS_ALLOW_ALL`
  - only for demo/testing, not production
- `STEGSTR_MAX_UPLOAD_MB`
  - default is `10`, but Vercel limits request bodies around 4.5 MB

## Important production note

The README clearly warns that without Blob storage and Upstash, the project still deploys, but carrier files and capsule logs will be stored in ephemeral function storage and can be lost between cold starts.

For production, always configure:

- Vercel Blob
- Upstash Redis

## Verify the deployment

After deployment, check the following URLs:

### Health check

```text
https://<your-backend-domain>.vercel.app/api/health
```

Expected result includes something like:

```json
{"ok":true,"service":"stegstr","storage":"blob","capsule_log":"upstash-kv",...}
```

### API docs

```text
https://<your-backend-domain>.vercel.app/docs
```

This should load the OpenAPI documentation UI.

## Local development (same code path)

You can run the API locally with:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn api.index:app --reload --port 8000
```

You can also run:

```bash
stegstr serve
```

## Security notes

The project is public by default and has no authentication layer. The README recommends treating the deployed URL as public and using Vercel access protection or a reverse proxy if you need sensitive restrictions.

## Deployment summary

The simple deployment flow is:

1. Push repo to GitHub
2. Import repo into Vercel
3. Set project type to `Other`
4. Add `BLOB_READ_WRITE_TOKEN`
5. Add `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN`
6. Add `STEGSTR_CORS_ORIGINS` if a frontend is used
7. Deploy
8. Verify `/api/health` and `/docs`

## Recommended production checklist

- [ ] GitHub repo is connected to Vercel
- [ ] Environment variables are configured
- [ ] Blob storage is enabled
- [ ] Upstash Redis is enabled
- [ ] CORS origin is set for the frontend
- [ ] API health endpoint returns OK
- [ ] OpenAPI docs load successfully

## Final note

This repository is a backend deployment artifact. If you are building a full app, you will usually pair it with a separate frontend repo that calls these API endpoints.
