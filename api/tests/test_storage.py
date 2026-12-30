import boto3
from botocore.exceptions import EndpointConnectionError
from moto import mock_aws

from app.settings import Settings
from app.storage import Storage

NEON = {
    "environment": "local",
    "aws_endpoint_url_s3": "https://s3.amazonaws.com",
    "aws_region": "us-east-1",
    "storage_bucket": "evidence",
    "aws_access_key_id": "id",
    "aws_secret_access_key": "secret",
}


@mock_aws
def test_storage_writes_reads_and_removes_its_own_file():
    s3 = boto3.client("s3", region_name="us-east-1")
    s3.create_bucket(Bucket="evidence")
    storage = Storage(Settings(**NEON))
    assert storage.state() == "ok"
    assert s3.list_objects_v2(Bucket="evidence")["KeyCount"] == 0


@mock_aws
def test_missing_bucket_is_unavailable_and_remembered(monkeypatch):
    storage = Storage(Settings(**NEON))
    assert storage.state() == "unavailable"
    monkeypatch.setattr(storage, "client", object())  # A second try would now crash
    assert storage.state() == "unavailable"


def test_no_connection_is_unavailable(monkeypatch):
    storage = Storage(Settings(**NEON))

    def fail(**_: object) -> None:
        raise EndpointConnectionError(endpoint_url="https://hidden")

    monkeypatch.setattr(storage.client, "put_object", fail)
    assert storage.state() == "unavailable"


def test_storage_can_be_left_off():
    assert Storage(Settings(environment="local")).state() == "off"


def test_links_are_signed_the_way_neon_accepts():
    neon = {
        **NEON,
        "aws_endpoint_url_s3": "https://storage.example",
        "aws_region": "ap-southeast-1",
    }
    client = Storage(Settings(**neon)).client
    link = client.generate_presigned_url("get_object", Params={"Bucket": "evidence", "Key": "k"})
    assert link.startswith("https://storage.example/evidence/k?")
    assert "X-Amz-Algorithm=AWS4-HMAC-SHA256" in link
    assert "ap-southeast-1" in link
