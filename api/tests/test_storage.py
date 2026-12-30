import boto3
from botocore.exceptions import EndpointConnectionError
from moto import mock_aws

from app.settings import Settings
from app.storage import Storage

R2 = {
    "environment": "local",
    "r2_endpoint": "https://s3.amazonaws.com",
    "r2_bucket": "evidence",
    "r2_access_key_id": "id",
    "r2_secret_access_key": "secret",
}


@mock_aws
def test_storage_writes_reads_and_removes_its_own_file():
    s3 = boto3.client("s3", region_name="us-east-1")
    s3.create_bucket(Bucket="evidence")
    storage = Storage(Settings(**R2))
    assert storage.state() == "ok"
    assert s3.list_objects_v2(Bucket="evidence")["KeyCount"] == 0


@mock_aws
def test_missing_bucket_is_unavailable_and_remembered(monkeypatch):
    storage = Storage(Settings(**R2))
    assert storage.state() == "unavailable"
    monkeypatch.setattr(storage, "client", object())  # A second try would now crash
    assert storage.state() == "unavailable"


def test_no_connection_is_unavailable(monkeypatch):
    storage = Storage(Settings(**R2))

    def fail(**_: object) -> None:
        raise EndpointConnectionError(endpoint_url="https://hidden")

    monkeypatch.setattr(storage.client, "put_object", fail)
    assert storage.state() == "unavailable"


def test_storage_can_be_left_off():
    assert Storage(Settings(environment="local")).state() == "off"
