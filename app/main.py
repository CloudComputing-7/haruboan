from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.start()
    yield
    scheduler.stop()


app = FastAPI(
    title="HaruBoan API",
    version="0.1.0",
    description="보안 뉴스레터 서비스 API",
    lifespan=lifespan,
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
