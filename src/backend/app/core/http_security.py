from fastapi import FastAPI, Request
from starlette.middleware.httpsredirect import HTTPSRedirectMiddleware


def configure_http_security(app: FastAPI, enforce_https: bool) -> None:
    """Cabeçalhos de segurança e, em produção, HTTPS obrigatório (RNF-SEG-03).

    O TLS em si é terminado pelo servidor/proxy reverso (ex.: Nginx, Caddy).
    Com `enforce_https`, requisições HTTP recebem redirecionamento para HTTPS e
    as respostas trazem HSTS. Atrás de um proxy, iniciar o uvicorn com
    `--proxy-headers` para que o esquema original (https) seja reconhecido.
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
