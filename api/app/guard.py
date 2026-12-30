"""Everything that happens to a request before and after the routes see it."""

import logging
import secrets
import time

import jwt
from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.problems import problem
from app.settings import Settings

log = logging.getLogger("app")

HEADERS = {
    "Cache-Control": "no-store",
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
    "Referrer-Policy": "no-referrer",
    "Strict-Transport-Security": "max-age=31536000",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
}


def signed_by_netlify(token: str, settings: Settings) -> bool:
    """Netlify signs every forwarded request with a secret only it and this API hold."""
    if settings.netlify_signing_secret is None:
        return settings.environment == "local"
    try:
        claims = jwt.decode(
            token,
            settings.netlify_signing_secret.get_secret_value(),
            algorithms=["HS256"],
            options={"require": ["exp", "iss", "netlify_id"]},
        )
    except jwt.InvalidTokenError:
        return False
    return (
        str(claims["iss"]).lower() == "netlify" and claims["netlify_id"] == settings.netlify_site_id
    )


class RateLimit:
    """Counts requests per visitor per minute. In memory, because the free plan runs one copy."""

    def __init__(self, per_minute: int) -> None:
        self.per_minute = per_minute
        self.minute = 0
        self.counts: dict[str, int] = {}

    def allows(self, visitor: str) -> bool:
        minute = int(time.monotonic() // 60)
        if minute != self.minute:
            self.minute, self.counts = minute, {}
        self.counts[visitor] = self.counts.get(visitor, 0) + 1
        return self.counts[visitor] <= self.per_minute


class Guard:
    def __init__(self, app: ASGIApp, settings: Settings) -> None:
        self.app = app
        self.settings = settings
        self.rate_limit = RateLimit(settings.requests_per_minute)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        trace_id = secrets.token_hex(8)
        scope.setdefault("state", {})["trace_id"] = trace_id
        started = False

        async def send_with_headers(message: Message) -> None:
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
                MutableHeaders(scope=message).update(HEADERS)
            await send(message)

        try:
            app = self.refusal(scope, trace_id) or self.app
            await app(scope, receive, send_with_headers)
        except Exception as error:
            # Only the type and place are logged: messages can hold figures or names.
            place = error.__traceback__
            while place and place.tb_next:
                place = place.tb_next
            where = f"{place.tb_frame.f_code.co_filename}:{place.tb_lineno}" if place else "?"
            log.error("Request %s failed: %s at %s", trace_id, type(error).__name__, where)
            if started:
                raise
            await problem(500, "Something went wrong on our side. Try again.", trace_id)(
                scope, receive, send_with_headers
            )

    def refusal(self, scope: Scope, trace_id: str) -> ASGIApp | None:
        if scope["path"] == "/healthz":
            return None
        headers = Headers(scope=scope)
        if not signed_by_netlify(headers.get("x-nf-sign", ""), self.settings):
            return problem(403, "Use the Export Passport website.", trace_id)
        # Trusted only now, because the signature shows that Netlify set it.
        if not self.rate_limit.allows(headers.get("x-nf-client-connection-ip", "unknown")):
            response = problem(429, "Too many requests. Wait a minute, then try again.", trace_id)
            response.headers["Retry-After"] = "60"
            return response
        return None
