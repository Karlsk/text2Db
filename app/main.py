from fastapi import FastAPI

from app.models.base import Base
from db.crud import engine
from api import all_routers

app = FastAPI(title="NL2SQL MVP", version="0.1.0")

for router in all_routers:
    app.include_router(router)


def ensure_tables():
    Base.metadata.create_all(engine)


@app.on_event("startup")
def _startup():
    ensure_tables()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8821, reload=True)
