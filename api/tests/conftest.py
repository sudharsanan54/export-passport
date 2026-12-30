import subprocess
import time
from collections.abc import Callable, Iterator

import jwt
import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from app import local_user
from app.database import prepare
from app.main import create_app
from app.settings import Settings

SECRET = "test-secret-that-is-long-enough-to-use"
SITE = "site-123"


def signature(secret: str = SECRET, **changes: object) -> str:
    claims = {
        "deploy_context": "production",
        "exp": int(time.time()) + 60,
        "iss": "Netlify",
        "netlify_id": SITE,
        "site_url": "https://example.netlify.app",
    }
    return jwt.encode({**claims, **changes}, secret, algorithm="HS256")


@pytest.fixture(scope="session")
def mongo() -> Iterator[str]:
    """A real MongoDB in Docker. Gives its host and port."""
    run = ["docker", "run", "--rm", "-d", "-p", "127.0.0.1::27017"]
    login = ["-e", "MONGO_INITDB_ROOT_USERNAME=owner", "-e", "MONGO_INITDB_ROOT_PASSWORD=owner"]
    name = subprocess.check_output([*run, *login, "mongo:8.0"], text=True).strip()
    try:
        port = subprocess.check_output(["docker", "port", name, "27017"], text=True).strip()
        address = port.splitlines()[0]
        for _ in range(60):
            try:
                with MongoClient(owner_url(address), serverSelectionTimeoutMS=500) as client:
                    client.admin.command("ping")
                break
            except PyMongoError:
                time.sleep(0.5)
        yield address
    finally:
        subprocess.run(["docker", "rm", "-f", name], check=False, capture_output=True)


def owner_url(address: str) -> str:
    return f"mongodb://owner:owner@{address}/?authSource=admin"


def api_url(address: str, database: str) -> str:
    return f"mongodb://api:local-only@{address}/?authSource={database}"


@pytest.fixture
def database(mongo: str, request: pytest.FixtureRequest) -> Iterator[str]:
    """A prepared, empty database with the restricted user. Gives its name."""
    name = f"t{abs(hash(request.node.nodeid)) % 10**10}"
    prepare(owner_url(mongo), name)
    local_user.create(owner_url(mongo), name, "api", "local-only")
    yield name
    with MongoClient(owner_url(mongo)) as client:
        client.drop_database(name)


@pytest.fixture
def make_client() -> Iterator[Callable[..., TestClient]]:
    opened: list[TestClient] = []

    def make(signed: bool = True, **settings: object) -> TestClient:
        base = {"netlify_signing_secret": SECRET, "netlify_site_id": SITE}
        app = create_app(Settings(**{**base, **settings}))  # type: ignore[arg-type]
        client = TestClient(app, base_url="https://testserver", raise_server_exceptions=False)
        if signed:
            client.headers["x-nf-sign"] = signature()
        client.__enter__()
        opened.append(client)
        return client

    yield make
    for client in opened:
        client.__exit__(None, None, None)
