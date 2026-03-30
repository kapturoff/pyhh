from pydantic import BaseModel


class StubResponse(BaseModel):
    success: bool = True
