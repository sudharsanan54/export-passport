from typing import Literal, Self

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Read from environment variables. `.env.example` explains each one."""

    environment: Literal["local", "production"] = "production"
    netlify_signing_secret: SecretStr | None = None
    netlify_site_id: str | None = None
    database_url: SecretStr | None = None
    database_name: str = "export_passport"
    storage_bucket: str | None = None
    # The names Neon shows on its Connect page, so they can be copied as they are
    aws_endpoint_url_s3: str | None = None
    aws_region: str | None = None
    aws_access_key_id: str | None = None
    aws_secret_access_key: SecretStr | None = None
    requests_per_minute: int = 120

    @model_validator(mode="after")
    def refuse_to_run_unprotected(self) -> Self:
        if self.environment == "local":
            return self
        if not self.netlify_signing_secret or not self.netlify_site_id:
            raise ValueError("Set NETLIFY_SIGNING_SECRET and NETLIFY_SITE_ID")
        if len(self.netlify_signing_secret.get_secret_value()) < 32:
            raise ValueError("NETLIFY_SIGNING_SECRET needs at least 32 characters")
        return self
