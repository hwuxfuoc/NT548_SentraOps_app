from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from prometheus_fastapi_instrumentator import Instrumentator
from app.rag import query as rag_query, call_ollama
from app.guardrail import check_input, check_output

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

    # RAG: lấy context từ ChromaDB
    context = rag_query(request.query)

    # LLM inference
    try:
        response_text = await call_ollama(request.query, context)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Ollama error: {str(e)}")

    # Output guardrail
    is_safe, reason = check_output(response_text)
    if not is_safe:
        return ChatResponse(response="", blocked=True, block_reason=reason)

    return ChatResponse(response=response_text)