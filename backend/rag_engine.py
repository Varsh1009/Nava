"""
CycleSync RAG Engine
Sets up LlamaIndex with ChromaDB for retrieval-augmented generation.
Uses HuggingFace embeddings (local) + Ollama LLaMA for generation.
"""

import chromadb
from llama_index.core import (
    VectorStoreIndex,
    Document,
    Settings,
    StorageContext,
)
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

from knowledge_base import ALL_DOCUMENTS


def init_llm():
    """Initialize Ollama LLaMA model."""
    return Ollama(
        model="llama3.1",     # or llama3, llama3.2 depending on your install
        base_url="http://localhost:11434",
        temperature=0.3,
        request_timeout=120,
    )


def init_embeddings():
    """Local HuggingFace embedding model — no API key needed."""
    return HuggingFaceEmbedding(
        model_name="BAAI/bge-small-en-v1.5",
        cache_folder="./embedding_cache",
    )


def build_index(persist_dir: str = "./chroma_db") -> VectorStoreIndex:
    """
    Build or load the ChromaDB-backed vector index.
    On first run, ingests all knowledge base documents.
    On subsequent runs, loads from persisted storage.
    """
    llm = init_llm()
    embed_model = init_embeddings()

    Settings.llm = llm
    Settings.embed_model = embed_model
    Settings.chunk_size = 512
    Settings.chunk_overlap = 50

    # Set up ChromaDB
    chroma_client = chromadb.PersistentClient(path=persist_dir)
    chroma_collection = chroma_client.get_or_create_collection("cyclesync")

    vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    # Check if already populated
    if chroma_collection.count() == 0:
        print("Ingesting knowledge base documents...")
        documents = [
            Document(text=doc, metadata=_extract_metadata(doc))
            for doc in ALL_DOCUMENTS
        ]
        index = VectorStoreIndex.from_documents(
            documents,
            storage_context=storage_context,
        )
        print(f"Ingested {len(documents)} documents.")
    else:
        print(f"Loading existing index ({chroma_collection.count()} chunks)...")
        index = VectorStoreIndex.from_vector_store(
            vector_store,
            storage_context=storage_context,
        )

    return index


def _extract_metadata(doc_text: str) -> dict:
    """Pull category tags from document content for filtered retrieval."""
    text = doc_text.upper()
    meta = {}
    if "PHASE:" in text:
        meta["category"] = "cycle_phase"
        for phase in ["MENSTRUAL", "FOLLICULAR", "OVULATORY", "LUTEAL"]:
            if phase in text:
                meta["phase"] = phase.lower()
    elif "DIET:" in text:
        meta["category"] = "nutrition"
        for diet in ["VEGETARIAN", "VEGAN", "NON-VEGETARIAN"]:
            if diet in text:
                meta["diet_type"] = diet.lower()
    elif "WORKOUT GUIDE:" in text:
        meta["category"] = "workout"
    elif "HYDRATION GUIDE:" in text:
        meta["category"] = "hydration"
    return meta


def query_rag(index: VectorStoreIndex, question: str, top_k: int = 3) -> str:
    """Query the RAG index and return a grounded response."""
    query_engine = index.as_query_engine(
        similarity_top_k=top_k,
        response_mode="compact",
    )
    response = query_engine.query(question)
    return str(response)


# ── Convenience: standalone test ──
if __name__ == "__main__":
    idx = build_index()
    ans = query_rag(idx, "What exercises should I do during my luteal phase?")
    print(ans)