# PRISM — Direct Cloudflare Deployment

## Why the original live buttons failed

The repository's original `frontend/app.js` called `/api/run`, but the static frontend did not contain that API. The Python endpoint lived in `scripts/server.py`, which works locally but cannot execute inside a static Cloudflare Pages deployment.

The release now includes a Cloudflare Worker entrypoint (`worker.js`) plus the same hosted API logic under `/api/run`. Static files are served from `frontend/`.

## Direct deployment

From the repository root:

```powershell
npx.cmd wrangler@latest login
npx.cmd wrangler@latest deploy
```

The configured Worker name is `prism`, matching the existing `prism.kyeyunejakim.workers.dev` service.

After deployment, open the Worker URL and test:

- RUN PRISM
- STEP TRACE
- RESET
- PROFESSOR MODE
- all CHALLENGE buttons
- navigation anchors

## Local research engine

The Python research engine remains the scientific source of truth:

```powershell
python -m pytest -q
python scripts/server.py
```

The hosted Worker is a presentation port of the research contract. It must not be used to manufacture benchmark claims.

## Deployment architecture

```text
Browser
   │
   ▼
Cloudflare Worker: prism
   ├── /api/run  → hosted PRISM/M33 demo logic
   └── /         → frontend/ static assets
                         │
                         ▼
                    Run / Step / Reset
```
