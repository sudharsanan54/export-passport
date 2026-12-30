"""Create the restricted API user on a local or test MongoDB. Atlas users are made by hand."""

import os

from pymongo import MongoClient
from pymongo.errors import OperationFailure

from app.database import API_ACTIONS, OPTIONS, Document


def create(owner_url: str, name: str, user: str, password: str) -> None:
    privileges = [
        {"resource": {"db": name, "collection": collection}, "actions": actions}
        for collection, actions in API_ACTIONS.items()
    ]
    with MongoClient[Document](owner_url, **OPTIONS) as client:
        db = client[name]
        for command, value, extra in (
            ("createRole", "export_passport_api", {"privileges": privileges, "roles": []}),
            ("createUser", user, {"pwd": password, "roles": ["export_passport_api"]}),
        ):
            try:
                db.command(command, value, **extra)
            except OperationFailure as error:
                if error.code not in (51002, 51003):  # Already there
                    raise


if __name__ == "__main__":
    create(os.environ["DATABASE_OWNER_URL"], "export_passport", "api", "local-only")
