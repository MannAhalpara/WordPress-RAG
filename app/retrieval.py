from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_ollama import OllamaEmbeddings

from app.config import (
    CHROMA_DIR as DEFAULT_CHROMA_DIR,
    EMBEDDING_MODEL as DEFAULT_EMBEDDING_MODEL,
    TOP_K as DEFAULT_TOP_K,
)

CHROMA_DIR = DEFAULT_CHROMA_DIR
EMBEDDING_MODEL = DEFAULT_EMBEDDING_MODEL
TOP_K = DEFAULT_TOP_K


def get_vector_store(
    persist_directory: str = CHROMA_DIR,
    model_name: str = EMBEDDING_MODEL,
) -> Chroma:
    """Loads and returns the persisted Chroma vector store."""
    embeddings = OllamaEmbeddings(model=model_name)
    return Chroma(
        persist_directory=persist_directory,
        embedding_function=embeddings,
    )


def get_retriever(
    k: int = 3,
    persist_directory: str = CHROMA_DIR,
    model_name: str = EMBEDDING_MODEL,
) -> BaseRetriever:
    """Creates a LangChain retriever from the persistent Chroma vector store."""
    vector_store = get_vector_store(
        persist_directory=persist_directory, model_name=model_name
    )
    return vector_store.as_retriever(search_kwargs={"k": k})


def retrieve_documents(
    query: str,
    k: int = 3,
    persist_directory: str = CHROMA_DIR,
    model_name: str = EMBEDDING_MODEL,
) -> list[Document]:
    """Retrieves top-k relevant LangChain Document chunks for a given query."""
    retriever = get_retriever(
        k=k, persist_directory=persist_directory, model_name=model_name
    )
    return retriever.invoke(query)


def retrieve_documents_with_scores(
    query: str,
    k: int = 3,
    persist_directory: str = CHROMA_DIR,
    model_name: str = EMBEDDING_MODEL,
) -> list[tuple[Document, float]]:
    """Retrieves top-k relevant Document chunks along with their similarity/distance scores."""
    vector_store = get_vector_store(
        persist_directory=persist_directory, model_name=model_name
    )
    return vector_store.similarity_search_with_score(query, k=k)
