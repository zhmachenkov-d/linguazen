import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db.migrate import upgrade_to_head


@asynccontextmanager
async def lifespan(app: FastAPI):
    await asyncio.to_thread(upgrade_to_head)
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}