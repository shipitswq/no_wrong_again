import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from backend.config import DATA_DIR, FRONTEND_DIR, HOST, PORT
from backend.router.submissions import router

app = FastAPI(title="错题本")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/frontend", StaticFiles(directory=str(FRONTEND_DIR)), name="frontend")
app.include_router(router)


@app.get("/")
async def root():
    return RedirectResponse(url="/frontend/index.html")


@app.on_event("startup")
async def startup():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    index_file = DATA_DIR / "index.json"
    if not index_file.exists():
        index_file.write_text('{"records": []}', encoding="utf-8")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host=HOST, port=PORT, reload=True)
