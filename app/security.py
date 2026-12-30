"""HTTP security boundary for a local portfolio API."""

import hmac
import os
from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware


def matches(secret, supplied):
    return bool(
        secret
        and len(secret) >= 32
        and supplied
        and hmac.compare_digest(secret.encode(), supplied.encode())
    )


def require_analyst(request: Request):
    if not matches(
        os.getenv("PORTFOLIO_ANALYST_TOKEN"),
        request.headers.get("x-portfolio-analyst-token"),
    ):
        raise HTTPException(403, "Analyst authorization required")


class Boundary:
    """Reject oversized (including streamed) bodies before JSON parsing."""

    def __init__(self, app, body_limit=1_000_000):
        self.app = app
        self.body_limit = body_limit

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        headers = dict(scope.get("headers", []))

        async def secured_send(message):
            if message["type"] == "http.response.start":
                message["headers"] = list(message.get("headers", [])) + [
                    (b"x-content-type-options", b"nosniff"),
                    (b"x-frame-options", b"DENY"),
                    (b"referrer-policy", b"no-referrer"),
                    (b"cache-control", b"no-store"),
                ]
            await send(message)

        async def reject(status, detail):
            await JSONResponse({"detail": detail}, status_code=status)(
                scope, receive, secured_send
            )

        api_token = os.getenv("PORTFOLIO_API_TOKEN")
        if api_token and scope["path"] != "/health":
            supplied = headers.get(b"authorization", b"").decode("latin-1")
            if not supplied.startswith("Bearer ") or not matches(
                api_token, supplied[7:]
            ):
                return await reject(401, "Authentication required")
        if scope["method"] in ("POST", "PUT", "PATCH"):
            if headers.get(b"content-encoding", b"identity").lower() != b"identity":
                return await reject(415, "Compressed request bodies are not supported")
            if (
                headers.get(b"content-type", b"").split(b";")[0].strip().lower()
                != b"application/json"
            ):
                return await reject(415, "Expected application/json")
            lengths = [v for k, v in scope.get("headers", []) if k == b"content-length"]
            if len(lengths) > 1 or (lengths and not lengths[0].isdigit()):
                return await reject(400, "Invalid content length")
            if lengths and (len(lengths[0]) > 10 or int(lengths[0]) > self.body_limit):
                return await reject(413, "Request body too large")
            body = bytearray()
            while True:
                message = await receive()
                if message["type"] == "http.disconnect":
                    return
                chunk = message.get("body", b"")
                if len(body) + len(chunk) > self.body_limit:
                    return await reject(413, "Request body too large")
                body.extend(chunk)
                if not message.get("more_body", False):
                    break
            delivered = False

            async def replay():
                nonlocal delivered
                if not delivered:
                    delivered = True
                    return {
                        "type": "http.request",
                        "body": bytes(body),
                        "more_body": False,
                    }
                return await receive()

            return await self.app(scope, replay, secured_send)
        return await self.app(scope, receive, secured_send)


def configure_security(app, body_limit=1_000_000):
    @app.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        # Pydantic's default payload can echo sensitive input.
        return JSONResponse({"detail": "Request validation failed"}, status_code=422)

    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1", "[::1]", "testserver"],
    )
    app.add_middleware(Boundary, body_limit=body_limit)
