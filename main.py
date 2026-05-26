"""
uvicorn main:app --port 8012 --reload
"""

import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from api.route import api_router


app = FastAPI(title="AI Research Assist")


# cors middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["t-id"],
)

# templates & static path
_base = os.path.dirname(__file__)
templates = Jinja2Templates(directory=os.path.join(_base, "templates"))
app.mount(
    "/static", StaticFiles(directory=os.path.join(_base, "static")), name="static"
)

# api routers
app.include_router(api_router, prefix="/api")


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/report", response_class=HTMLResponse)
def report(request: Request, topic: str = ""):
    return templates.TemplateResponse(
        "report.html", {"request": request, "topic": topic}
    )


@app.get("/health", tags=["Health"])
async def health_check():
    return JSONResponse(content={"status": "ok"}, status_code=200)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0")
