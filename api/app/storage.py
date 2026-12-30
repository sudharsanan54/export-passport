"""Neon Object Storage, through its S3-compatible address."""

import time
from typing import Any, Literal

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from app.settings import Settings

State = Literal["ok", "off", "unavailable"]
CHECK_EVERY_SECONDS = 600


class Storage:
    def __init__(self, settings: Settings) -> None:
        self.bucket = settings.storage_bucket
        self.client: Any = None
        self.checked: tuple[float, State] | None = None
        secret = settings.aws_secret_access_key
        if self.bucket and settings.aws_endpoint_url_s3 and settings.aws_access_key_id and secret:
            self.client = boto3.client(
                "s3",
                endpoint_url=settings.aws_endpoint_url_s3,
                region_name=settings.aws_region,
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=secret.get_secret_value(),
                config=Config(
                    # Neon accepts only these two; the library's defaults differ
                    signature_version="s3v4",
                    s3={"addressing_style": "path"},
                    connect_timeout=3,
                    read_timeout=5,
                    retries={"max_attempts": 1},
                ),
            )

    def state(self) -> State:
        """Write, read and remove a tiny file. Remembered for a while, as each try is counted."""
        if self.client is None:
            return "off"
        if self.checked and time.monotonic() - self.checked[0] < CHECK_EVERY_SECONDS:
            return self.checked[1]
        file = {"Bucket": self.bucket, "Key": "health/probe"}
        state: State = "unavailable"
        try:
            self.client.put_object(**file, Body=b"ok")
            if self.client.get_object(**file)["Body"].read() == b"ok":
                state = "ok"
            self.client.delete_object(**file)
        except (BotoCoreError, ClientError):
            state = "unavailable"
        self.checked = (time.monotonic(), state)
        return state
