"""What the host starts: `uvicorn app.server:app`."""

from app.main import create_app
from app.settings import Settings

app = create_app(Settings())
