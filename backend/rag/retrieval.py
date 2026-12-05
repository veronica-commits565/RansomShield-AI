from pathlib import Path
from backend.rag.document_loader import load_documents
from backend.rag.text_splitter import split_text
from backend.rag.embeddings import EmbeddingModel
from backend.rag.vector_store import VectorStore

BASE_DIR = Path(__file__).resolve().parents[1] / "knowledge_base"
documents, embedding_model, vector_store = [], EmbeddingModel(), VectorStore()
_initialized = False


def initialize_rag():
    global documents, _initialized
    if _initialized:
        return
    loaded = load_documents(str(BASE_DIR))
    documents = [{"text": chunk, "source": doc["source"]}
                 for doc in loaded for chunk in split_text(doc["text"]) if chunk.strip()]
    if documents:
        vector_store.add_documents(documents, embedding_model.create_embeddings([d["text"] for d in documents]))
    _initialized = True


def retrieve_context(query):
    initialize_rag()
    if not documents:
        return []
    return vector_store.search(embedding_model.query_embedding(query))
