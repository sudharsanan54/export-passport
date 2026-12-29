import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime

import pytest
from conftest import api_url, owner_url
from pymongo import MongoClient
from pymongo.errors import OperationFailure, WriteError

from app.database import prepare

ID = "a" * 64


def test_status_is_ready(make_client, mongo, database):
    client = make_client(database_url=api_url(mongo, database), database_name=database)
    response = client.get("/api/v1/status")
    assert (response.status_code, response.json()) == (200, {"database": "ok", "storage": "off"})


def test_status_without_a_database_gives_no_address(make_client):
    client = make_client(
        database_url="mongodb://api:hidden@127.0.0.1:9/?serverSelectionTimeoutMS=300"
    )
    for path in ("/api/v1/status", "/api/v1/session-check"):
        response = client.get(path, cookies={"__Host-ep_session": "x"})
        assert response.status_code == 503
        assert response.headers["content-type"] == "application/problem+json"
        assert "127.0.0.1" not in response.text and "hidden" not in response.text
    assert client.get("/healthz").status_code == 200
    assert make_client().get("/api/v1/status").status_code == 503


def test_status_waits_for_the_new_schema(make_client, mongo, database):
    with MongoClient(owner_url(mongo)) as owner:
        owner[database]["meta"].update_one({"_id": "schema"}, {"$set": {"version": 0}})
    client = make_client(database_url=api_url(mongo, database), database_name=database)
    assert client.get("/api/v1/status").status_code == 503


def test_api_user_cannot_change_or_delete_a_pack(mongo, database):
    with MongoClient(api_url(mongo, database)) as client:
        db = client[database]
        db["packs"].insert_one({"_id": ID})
        assert db["packs"].count_documents({"_id": ID}) == 1
        attempts = [
            lambda: db["packs"].update_one({"_id": ID}, {"$set": {"x": 1}}),
            lambda: db["packs"].replace_one({"_id": ID}, {"x": 1}),
            lambda: db["packs"].delete_one({"_id": ID}),
            lambda: db["packs"].drop(),
            lambda: db["sessions"].aggregate([{"$out": "packs"}]),
            lambda: db["sessions"].aggregate([{"$merge": "packs"}]),
            lambda: db["packs"].rename("other"),
            lambda: db["meta"].insert_one({"x": 1}),
            lambda: db["something_new"].insert_one({"x": 1}),
            lambda: db.command("collMod", "packs", validator={}),
            lambda: db["packs"].insert_one({"_id": "not-a-hash"}, bypass_document_validation=True),
        ]
        for number, attempt in enumerate(attempts):
            with pytest.raises(OperationFailure) as refused:
                attempt()
            assert refused.value.code == 13, f"attempt {number}: {refused.value}"
        with pytest.raises(WriteError):
            db["packs"].insert_one({"_id": "not-a-hash"})


def test_two_copies_can_prepare_at_once(mongo):
    name = "prepare_race"
    try:
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(lambda _: prepare(owner_url(mongo), name), range(4)))
        with MongoClient(owner_url(mongo)) as client:
            assert set(client[name].list_collection_names()) == {"meta", "packs", "sessions"}
            assert client[name]["meta"].find_one({"_id": "schema"})["version"] == 1
            assert "expires_at_1" in client[name]["sessions"].index_information()
    finally:
        with MongoClient(owner_url(mongo)) as client:
            client.drop_database(name)


def test_start_continues_when_the_database_is_away():
    env = {"DATABASE_OWNER_URL": "mongodb://owner:hidden@127.0.0.1:9/?serverSelectionTimeoutMS=300"}
    run = subprocess.run(
        [sys.executable, "-m", "app.prepare"], env=env, capture_output=True, text=True
    )
    assert run.returncode == 0
    assert "did not answer" in run.stderr and "hidden" not in run.stderr


def test_cookie_works_after_a_restart(make_client, mongo, database):
    settings = {"database_url": api_url(mongo, database), "database_name": database}
    first = make_client(**settings)
    assert first.get("/api/v1/session-check").json() == {"remembered": False}
    started = first.post("/api/v1/session-check")
    parts = {part.strip().lower() for part in started.headers["set-cookie"].split(";")[1:]}
    assert parts == {"httponly", "secure", "samesite=lax", "path=/", "max-age=600"}
    token = first.cookies["__Host-ep_session"]

    second = make_client(**settings)
    cookies = {"__Host-ep_session": token}
    assert second.get("/api/v1/session-check", cookies=cookies).json() == {"remembered": True}
    cookies = {"__Host-ep_session": "someone-elses"}
    third = make_client(**settings)
    assert third.get("/api/v1/session-check", cookies=cookies).json() == {"remembered": False}

    with MongoClient(owner_url(mongo)) as owner:
        assert token not in str(list(owner[database]["sessions"].find()))
        owner[database]["sessions"].update_many(
            {}, {"$set": {"expires_at": datetime(2020, 1, 1, tzinfo=UTC)}}
        )
    assert first.get("/api/v1/session-check").json() == {"remembered": False}
