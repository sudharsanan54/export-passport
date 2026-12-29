#!/bin/sh
set -e
python -m app.prepare
# The API itself never sees the owner's address.
unset DATABASE_OWNER_URL
exec uvicorn app.server:app --host 0.0.0.0 --port "${PORT:-8080}" --no-access-log --no-server-header
