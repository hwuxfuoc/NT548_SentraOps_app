import httpx
import chromadb
from sentence_transformers import SentenceTransformer

# Model nhỏ, chạy được trên CPU
_embed_model = SentenceTransformer("all-MiniLM-L6-v2")

# ChromaDB kết nối qua HTTP (pod riêng trong Docker Compose / k8s)
_chroma_client = chromadb.HttpClient(
    host="chroma",   # service name trong Docker Compose và k8s
    port=8000,
)
_collection = _chroma_client.get_or_create_collection("sentraops-docs")


def add_documents(texts: list[str], ids: list[str]) -> None:
    embeddings = _embed_model.encode(texts).tolist()
    _collection.add(documents=texts, embeddings=embeddings, ids=ids)


def query(user_query: str, top_k: int = 3) -> str:
    query_embedding = _embed_model.encode([user_query]).tolist()
    results = _collection.query(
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
    ollama_url = "http://ollama:11434"  # service name trong Docker Compose / k8s
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"{ollama_url}/api/generate",
            json={
                "model": "qwen2.5:0.5b",
                "prompt": full_prompt,
                "stream": False,
            },
        )
        response.raise_for_status()
        return response.json().get("response", "")