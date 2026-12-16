from fastapi import FastAPI, Request
from starlette.middleware.httpsredirect import HTTPSRedirectMiddleware


def configure_http_security(app: FastAPI, enforce_https: bool) -> None:
    """Security headers and, in production, mandatory HTTPS (RNF-SEG-03).

    TLS itself is terminated by the server/reverse proxy (e.g., Nginx, Caddy).
    With `enforce_https`, HTTP requests are redirected to HTTPS and
    responses include HSTS. Behind a proxy, start uvicorn with
    `--proxy-headers` so that the original scheme (https) is recognized.
    """
    if enforce_https:
        app.add_middleware(HTTPSRedirectMiddleware)

    @app.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        if enforce_https:
            response.headers.setdefault(
                "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
            )
        return response
