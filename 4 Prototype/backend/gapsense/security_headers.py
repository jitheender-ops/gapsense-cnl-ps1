"""Pure-ASGI middleware: security response headers (T10) and a request body cap (T8).

Pure ASGI rather than BaseHTTPMiddleware: no per-request task, streaming bodies untouched.
"""
from starlette.datastructures import Headers, MutableHeaders
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse

from .auth import DEV

MAX_BODY = 64 * 1024

_HEADERS = {
    # Vite builds ship no inline script; React sets styles through the CSSOM, which CSP allows.
    "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; object-src 'none'; "
                               "base-uri 'self'; form-action 'self'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Resource-Policy": "same-origin",
}
if not DEV:
    _HEADERS["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"


class SecurityMiddleware:
    def __init__(self, app, max_body: int = MAX_BODY):
        self.app, self.max_body = app, max_body

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        api = scope["path"].startswith(("/api/", "/bc/"))   # JSON data routes, including the BC mock

        async def send_with_headers(message):
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                for k, v in _HEADERS.items():
                    headers.setdefault(k, v)
                if api:
                    headers.setdefault("Cache-Control", "no-store")  # account data stays out of caches
            await send(message)

        declared = Headers(scope=scope).get("content-length")
        if declared and declared.isdigit() and int(declared) > self.max_body:
            response = JSONResponse({"detail": "Request body too large"}, status_code=413)
            return await response(scope, receive, send_with_headers)

        seen = 0

        async def capped_receive():
            """Chunked bodies carry no content-length. FastAPI re-raises HTTPException from body
            reading and its exception handler renders the usual {"detail"} 413."""
            nonlocal seen
            message = await receive()
            if message["type"] == "http.request":
                seen += len(message.get("body", b""))
                if seen > self.max_body:
                    raise HTTPException(413, "Request body too large")
            return message

        await self.app(scope, capped_receive, send_with_headers)
