from fastapi import FastAPI

from .routers import chiselmon, lastfm

app = FastAPI(title="Turtl API")

app.include_router(chiselmon.router)
app.include_router(lastfm.router)


@app.get("/")
async def root():
    return {"status": "ok"}
