from typing import Literal

from pydantic import BaseModel


class StubResponse(BaseModel):
    success: bool = True


class StartImportResponse(BaseModel):
    status: Literal["started", "already_running"]


class ImportStatusResponse(BaseModel):
    status: Literal["idle", "running", "error"]
    error: str | None = None
