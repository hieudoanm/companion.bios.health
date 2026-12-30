"""Development server entry point."""

import uvicorn

from bios_api.app import create_app

app = create_app()


def run() -> None:
    uvicorn.run("bios_api.main:app", host="127.0.0.1", port=8000, reload=False)
