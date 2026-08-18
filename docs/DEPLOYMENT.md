# Deployment

## Local

```bash
python scripts/server.py
```

The browser experience is served on port 8000 and calls the same Python research engine through `/api/run`.

## Container

```bash
docker build -t prism-apex .
docker run --rm -p 8000:8000 prism-apex
```

Then open `http://127.0.0.1:8000`.

The frontend itself is static and can also be hosted by a static web server, but the live **Run PRISM** experience requires the Python API service.
