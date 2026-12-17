def main() -> None:
    import uvicorn

    uvicorn.run("langchain_project_6.main:app", host="127.0.0.1", port=8000)


__all__ = ["main"]
