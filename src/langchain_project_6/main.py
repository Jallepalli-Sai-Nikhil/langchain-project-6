
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from langchain_project_6.api.routes import chat, orders, sessions


BASE_DIR = Path(__file__).resolve().parent


app = FastAPI(
    title="Order Helper AI",
    description="Context-aware AI order support assistant",
    version="1.0.0",
)

app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static",
)

templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={},
    )


app.include_router(orders.router)
app.include_router(chat.router)
app.include_router(sessions.router)


@app.get("/health")
def health():
    return {"status": "ok"}
