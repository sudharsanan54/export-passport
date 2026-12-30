"""One error format for the whole API: Problem Details (RFC 9457)."""

from http import HTTPStatus
from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException


def problem(status: int, detail: str, trace_id: str, **extra: Any) -> JSONResponse:
    body = {
        "type": "about:blank",
        "title": HTTPStatus(status).phrase,
        "status": status,
        "detail": detail,
        "traceId": trace_id,
        **extra,
    }
    return JSONResponse(body, status, media_type="application/problem+json")


async def on_http_error(request: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, HTTPException)  # noqa: S101
    response = problem(error.status_code, str(error.detail), request.state.trace_id)
    response.headers.update(error.headers or {})
    return response


async def on_invalid_input(request: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, RequestValidationError)  # noqa: S101
    # The rejected value is left out: it may be private, and it may be huge.
    errors = [{"field": list(e["loc"]), "message": e["msg"]} for e in error.errors()]
    return problem(422, "Check the listed fields.", request.state.trace_id, errors=errors)
