"""Run before the API starts, as the database owner: `python -m app.prepare`."""

import os
import sys

from pymongo.errors import ConnectionFailure

from app.database import prepare


def main() -> int:
    url = os.environ.get("DATABASE_OWNER_URL")
    if not url:
        print("DATABASE_OWNER_URL is not set, so the database was not prepared.", file=sys.stderr)
        return 0
    try:
        prepare(url, os.environ.get("DATABASE_NAME", "export_passport"))
    except ConnectionFailure:
        # Start anyway: /healthz must answer, and /status stays 503 until the schema is right.
        print("The database did not answer, so it was not prepared.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
