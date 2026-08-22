import os
import shutil
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.ingestion import fetch_wordpress_documents

from app.config import CHROMA_DIR as DEFAULT_CHROMA_DIR
from app.config import EMBEDDING_MODEL as DEFAULT_EMBEDDING_MODEL

CHROMA_DIR = DEFAULT_CHROMA_DIR
EMBEDDING_MODEL = DEFAULT_EMBEDDING_MODEL


def create_chunks(
    documents: list[Document], chunk_size: int = 1000, chunk_overlap: int = 150
) -> list[Document]:
    """Splits documents into text chunks and assigns a unique passage_id to each chunk."""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    chunks = []
    for doc in documents:
        doc_chunks = text_splitter.split_documents([doc])
        for idx, chunk in enumerate(doc_chunks):
            chunk.metadata["passage_id"] = (
                f"{doc.metadata.get('post_id')}_chunk_{idx}"
            )
            chunks.append(chunk)
    return chunks


def build_chroma_index(
    chunks: list[Document],
    persist_directory: str = CHROMA_DIR,
    model_name: str = EMBEDDING_MODEL,
) -> Chroma:
    """Embeds chunks using OllamaEmbeddings and stores them in a persistent local Chroma database.

    Cleans the directory prior to building to ensure repeatable indexing.
    """
    if os.path.exists(persist_directory):
        shutil.rmtree(persist_directory)

    embeddings = OllamaEmbeddings(model=model_name)
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_directory,
        collection_metadata={"hnsw:space": "cosine"},
    )
    return vector_store


def run_pipeline() -> tuple[list[Document], list[Document], Chroma]:
    """Runs the full ingestion, chunking, and indexing pipeline."""
    documents = fetch_wordpress_documents()
    chunks = create_chunks(documents)
    vector_store = build_chroma_index(chunks)
    return documents, chunks, vector_store


if __name__ == "__main__":
    docs, chunks, vs = run_pipeline()
    print(
        f"Indexed {len(docs)} WordPress documents into {len(chunks)} chunks in '{CHROMA_DIR}'."
    )
