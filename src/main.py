from fastapi import FastAPI

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello from Nix + FastAPI!"}


@app.get("/weather")
async def weather():
    return {"condition": "Rainy"}
