import logging

from fastapi import FastAPI, HTTPException
from fastapi.concurrency import run_in_threadpool
from prometheus_fastapi_instrumentator import Instrumentator
from pydantic import BaseModel

from app.guardrail import check_input, check_output
from app.rag import call_ollama
from app.rag import query as rag_query

logger = logging.getLogger("sentraops")

raise RuntimeError("Simulated crash for demo")

app = FastAPI(title="SentraOps")

# Expose /metrics cho Prometheus
Instrumentator().instrument(app).expose(app)


class ChatRequest(BaseModel):
    query: str


class ChatResponse(BaseModel):
    response: str
    blocked: bool = False
    block_reason: str = ""


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    # Input guardrail
    is_safe, reason = check_input(request.query)
    if not is_safe:
        return ChatResponse(response="", blocked=True, block_reason=reason)

    try:
        # RAG: lấy context từ ChromaDB (hàm đồng bộ -> chạy trong threadpool, không chặn event loop)
        context = await run_in_threadpool(rag_query, request.query)
        # LLM inference
        response_text = await call_ollama(request.query, context)
    except Exception as exc:
        # Chroma hoặc Ollama lỗi -> 503, log chi tiết nhưng không trả stacktrace cho client
        logger.exception("RAG pipeline failed")
        raise HTTPException(status_code=503, detail="LLM backend unavailable") from exc

    # Output guardrail
    is_safe, reason = check_output(response_text)
    if not is_safe:
        return ChatResponse(response="", blocked=True, block_reason=reason)

    return ChatResponse(response=response_text)