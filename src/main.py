from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import chiselmon, draftout, lastfm, umami

app = FastAPI(title="Turtl API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
)

app.include_router(chiselmon.router)
app.include_router(draftout.router)
app.include_router(lastfm.router)
app.include_router(umami.router)


@app.get("/")
async def root():
    return {"status": "ok"}
