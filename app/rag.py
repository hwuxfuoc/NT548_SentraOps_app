import os

import httpx

# Cấu hình qua biến môi trường; giá trị mặc định khớp service name trong Docker Compose / k8s
CHROMA_HOST = os.getenv("CHROMA_HOST", "chroma")
CHROMA_PORT = int(os.getenv("CHROMA_PORT", "8000"))
COLLECTION_NAME = os.getenv("CHROMA_COLLECTION", "sentraops-docs")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen2.5:0.5b")
EMBED_MODEL = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")

# Lazy init: KHÔNG load model / kết nối Chroma lúc import.
# Nhờ vậy pytest trong CI import được app.main mà không cần Chroma,
# và pod không crash khi Chroma chưa sẵn sàng.
_embed_model = None
_collection = None


def _get_embed_model():
    global _embed_model
    if _embed_model is None:
        from sentence_transformers import SentenceTransformer

        _embed_model = SentenceTransformer(EMBED_MODEL)
    return _embed_model


def _get_collection():
    global _collection
    if _collection is None:
        import chromadb

        client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)
        _collection = client.get_or_create_collection(COLLECTION_NAME)
    return _collection


def add_documents(texts: list[str], ids: list[str]) -> None:
    embeddings = _get_embed_model().encode(texts).tolist()
    _get_collection().add(documents=texts, embeddings=embeddings, ids=ids)


def query(user_query: str, top_k: int = 3) -> str:
    query_embedding = _get_embed_model().encode([user_query]).tolist()
    results = _get_collection().query(
        query_embeddings=query_embedding,
        n_results=top_k,
        include=["documents"],
    )
    documents = results.get("documents", [[]])[0]
    if not documents:
        return ""
    return "\n".join(documents)


async def call_ollama(prompt: str, context: str) -> str:
    full_prompt = f"""Context:\n{context}\n\nQuestion: {prompt}\n\nAnswer:"""
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": LLM_MODEL,
                "prompt": full_prompt,
                "stream": False,
            },
        )
        response.raise_for_status()
        return response.json().get("response", "")