from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Any, List, Optional

from app.answer_chain import generate_answer
from app.cache import query_cache
from app.indexing import run_pipeline

app = FastAPI(
    title="WordPress RAG Knowledge Assistant API",
    version="1.0.0",
    description="REST API for local WordPress RAG Question Answering and Re-indexing.",
)

# Enable CORS for local development & WordPress plugin compatibility
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuestionRequest(BaseModel):
    question: str = Field(..., description="User query question string")


class SourceItem(BaseModel):
    title: str
    url: str


class RetrievedItem(BaseModel):
    post_id: Optional[int] = None
    source_title: Optional[str] = None
    url: Optional[str] = None
    passage_id: Optional[str] = None
    score: float
    text: str


class AskResponse(BaseModel):
    answer: str
    sources: List[SourceItem]
    retrieved: List[RetrievedItem]


class ReindexResponse(BaseModel):
    status: str
    documents: int
    chunks: int


@app.get("/health", summary="Health Check")
def health_check():
    """Simple health check endpoint."""
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse, summary="Ask Question")
def ask_question(request: QuestionRequest):
    """Answers a user question using the local WordPress RAG pipeline and in-memory cache."""
    clean_question = request.question.strip() if request.question else ""
    if not clean_question:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question string must be non-empty.",
        )

    try:
        # Check cache first
        cached_res = query_cache.get(clean_question)
        if cached_res:
            res = cached_res
        else:
            res = generate_answer(clean_question)
            query_cache.set(clean_question, res)

        return {
            "answer": res.get("answer", ""),
            "sources": res.get("sources", []),
            "retrieved": res.get("retrieved", []),
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating answer: {str(e)}",
        )


@app.post("/reindex", response_model=ReindexResponse, summary="Re-index WordPress Content")
def reindex_content():
    """Triggers the WordPress ingestion and Chroma vector indexing pipeline on demand."""
    try:
        docs, chunks, _ = run_pipeline()
        query_cache.clear()
        return {
            "status": "success",
            "documents": len(docs),
            "chunks": len(chunks),
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Re-indexing failed: {str(e)}",
        )
