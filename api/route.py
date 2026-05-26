from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sse_starlette.sse import EventSourceResponse
from api.views import stream_research, stream_followup
from core.log_config import log_message


api_router = APIRouter()


@api_router.get("/stream")
async def research_stream(topic: str):
    try:
        return EventSourceResponse(stream_research(topic))
    except Exception as e:
        log_message(f"research_stream failed | topic={topic!r} | {e}", error=True)
        return JSONResponse(status_code=500, content={"detail": str(e)})


@api_router.get("/followup")
async def followup_stream(topic: str, question: str):
    try:
        return EventSourceResponse(stream_followup(topic, question))
    except Exception as e:
        log_message(
            f"followup_stream failed | topic={topic!r} | question={question!r} | {e}",
            error=True,
        )
        return JSONResponse(status_code=500, content={"detail": str(e)})
