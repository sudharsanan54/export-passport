"""Collections, their rules, and what the API's database user may do."""

from datetime import UTC, datetime
from typing import Any

from pymongo import AsyncMongoClient, MongoClient
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import CollectionInvalid, PyMongoError

from app.settings import Settings

Document = dict[str, Any]

# Raise this when COLLECTIONS or INDEXES change. The API reports itself unready until they match.
SCHEMA_VERSION = 1

COLLECTIONS: dict[str, Document] = {
    "meta": {},
    "sessions": {
        "bsonType": "object",
        "required": ["_id", "expires_at"],
        "properties": {
            "_id": {"bsonType": "string", "pattern": "^[0-9a-f]{64}$"},
            "expires_at": {"bsonType": "date"},
        },
    },
    "packs": {
        "bsonType": "object",
        "required": ["_id"],
        "properties": {"_id": {"bsonType": "string", "pattern": "^[0-9a-f]{64}$"}},
    },
}

# The API's role. Atlas needs the same list entered by hand: see docs/runbook.md.
API_ACTIONS = {
    "meta": ["find"],
    "sessions": ["find", "insert", "remove"],
    "packs": ["find", "insert"],
}

OPTIONS: Document = {"serverSelectionTimeoutMS": 5000, "connectTimeoutMS": 5000, "tz_aware": True}


def connect(settings: Settings) -> AsyncMongoClient[Document] | None:
    if settings.database_url is None:
        return None
    # A small pool: one free server copy, and a free cluster shared by every connection.
    return AsyncMongoClient(settings.database_url.get_secret_value(), maxPoolSize=10, **OPTIONS)


def prepare(owner_url: str, name: str) -> None:
    """Create or update collections as the owner. Safe to run many times, or twice at once."""
    with MongoClient[Document](owner_url, **OPTIONS) as client:
        db = client[name]
        done = db["meta"].find_one({"_id": "schema"})
        if done and done["version"] >= SCHEMA_VERSION:
            return
        for collection, schema in COLLECTIONS.items():
            validator = {"$jsonSchema": schema} if schema else {}
            try:
                db.create_collection(collection, validator=validator)
            except CollectionInvalid:
                db.command("collMod", collection, validator=validator)
            except PyMongoError as error:
                if getattr(error, "code", None) != 48:  # Another copy created it first
                    raise
                db.command("collMod", collection, validator=validator)
        db["sessions"].create_index("expires_at", expireAfterSeconds=0)
        db["meta"].update_one({"_id": "schema"}, {"$max": {"version": SCHEMA_VERSION}}, upsert=True)


async def is_ready(db: AsyncDatabase[Document]) -> bool:
    try:
        schema = await db["meta"].find_one({"_id": "schema"})
    except PyMongoError:
        return False
    return schema is not None and schema["version"] >= SCHEMA_VERSION


def now() -> datetime:
    return datetime.now(UTC)
