# CrawlLoom

**Framework Preview** — a lightweight FastAPI-based crawler API framework.

This repository is an early framework scaffold for exploring the project structure, API conventions, and application plumbing. It is not a production-ready crawler: the Douyin endpoints are placeholders that return HTTP `501`, and the signing service is not wired into the application. The example endpoint is a small end-to-end reference for the router → schema → service structure.

## Quick start

Development:

```bash
uv sync
uv run uvicorn app.server:app --host 0.0.0.0 --port 5000
```

The health check and API reference need no Redis, MongoDB, or Node.js process:

```bash
curl http://127.0.0.1:5000/health
```

Open the Scalar API reference at http://127.0.0.1:5000/scalar.

### Working GET example

`GET /example` uses the same framework conventions as the platform routes: a Pydantic request/response schema, an application-scoped `ExampleService`, FastAPI dependency injection, and `make_router` with the standard `X-Auth` and Redis-backed rate-limit dependencies. It performs a real HTTPS GET with `httpx`; `url` is an optional query parameter that defaults to [example.com](https://example.com/).

Configure a copy of `.env.example` as `.env` and start Redis. For a local standalone Redis, set at least:

```dotenv
AUTH_STRING=["demo-token"]
REDIS_MODE=standalone
REDIS_URL=redis://127.0.0.1:6379/0
```

Then call the endpoint with the authentication and request-ID headers:

```bash
curl -H "X-Auth: demo-token" -H "X-Request-ID: demo-1" http://127.0.0.1:5000/example
```

The response has the usual envelope:

```json
{
  "code": 200,
  "message": "Success",
  "data": {
    "url": "https://example.com/",
    "statusCode": 200,
    "contentType": "text/html; charset=utf-8",
    "title": "Example Domain"
  },
  "requestId": "demo-1"
}
```

Pass a different URL with `?url=https://example.com/` if needed. Without a valid `X-Auth` token or request ID, or when Redis is unavailable, the route returns the same framework error envelope as the platform APIs.

## Framework Preview scope

- Included: FastAPI application wiring, Scalar docs, response envelopes, authentication and Redis-backed rate limiting, service lifecycle hooks, optional Mongo telemetry, and one working HTTP GET example built with schemas and a DI-managed service.
- Not included: production crawler implementations, production readiness guarantees, or a test suite for the application.
- The `test/locustfile.py` file is a generic Locust load-testing script, not an application test suite.

## Production command

The Gunicorn command is intended for Linux/macOS only (Gunicorn is not installed on Windows):

```bash
uv sync --no-dev
uv run --no-dev gunicorn -c gunicorn.conf.py app.server:app
```
