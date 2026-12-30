import hashlib
import secrets
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, Cookie, Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import PyMongoError
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import database, problems
from app.guard import Guard
from app.settings import Settings
from app.storage import State, Storage

COOKIE = "__Host-ep_session"
router = APIRouter(prefix="/api/v1")


def get_database(request: Request) -> AsyncDatabase[database.Document]:
    db: AsyncDatabase[database.Document] | None = request.app.state.db
    if db is None:
        raise HTTPException(503, "The database is not connected yet.")
    return db


DatabaseDep = Annotated[AsyncDatabase[database.Document], Depends(get_database)]


class Status(BaseModel):
    database: Literal["ok"]
    storage: State


class SessionCheck(BaseModel):
    remembered: bool


@router.get("/status")
async def status(request: Request, db: DatabaseDep) -> Status:
    if not await database.is_ready(db):
        raise HTTPException(503, "The database is not answering. Try again in a minute.")
    storage: Storage = request.app.state.storage
    return Status(database="ok", storage=await run_in_threadpool(storage.state))


# Proves that cookies survive the trip through Netlify. Slice 2 replaces both with real sign-in.
@router.post("/session-check")
async def start_session_check(response: Response, db: DatabaseDep) -> SessionCheck:
    token = secrets.token_urlsafe(32)
    lifetime = timedelta(minutes=10)
    await db["sessions"].insert_one({"_id": digest(token), "expires_at": database.now() + lifetime})
    response.set_cookie(
        COOKIE, token, max_age=int(lifetime.total_seconds()), secure=True, httponly=True,
        samesite="lax", path="/",
    )  # fmt: skip
    return SessionCheck(remembered=True)


@router.get("/session-check")
async def read_session_check(
    db: DatabaseDep, token: Annotated[str | None, Cookie(alias=COOKIE, max_length=100)] = None
) -> SessionCheck:
    if token is None:
        return SessionCheck(remembered=False)
    found = await db["sessions"].find_one(
        {"_id": digest(token), "expires_at": {"$gt": database.now()}}
    )
    return SessionCheck(remembered=found is not None)


def digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


async def on_database_error(request: Request, error: Exception) -> Response:
    detail = "The database is not answering. Try again in a minute."
    return problems.problem(503, detail, request.state.trace_id)


def create_app(settings: Settings) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        client = database.connect(settings)
        app.state.db = client[settings.database_name] if client else None
        app.state.storage = Storage(settings)
        yield
        if client:
            await client.close()

    app = FastAPI(lifespan=lifespan, openapi_url=None, max_body_size=1_000_000)
    app.add_middleware(Guard, settings=settings)
    app.add_exception_handler(StarletteHTTPException, problems.on_http_error)
    app.add_exception_handler(RequestValidationError, problems.on_invalid_input)
    app.add_exception_handler(PyMongoError, on_database_error)
    app.include_router(router)

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        """Must not touch the database: the host restarts the API when this fails."""
        return {"status": "ok"}

    return app
