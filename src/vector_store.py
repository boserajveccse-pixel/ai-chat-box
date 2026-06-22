from pathlib import Path
from typing import List

from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter

CHROMA_DIR = Path("data/chroma_db")
COLLECTION_NAME = "supportmind_kb"


def get_vector_store() -> Chroma:
    embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
    return Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_DIR),
        embedding_function=embeddings,
    )


def process_and_store_documents(documents: List[Document]) -> int:
    """Split documents and add chunks into Chroma vector DB."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=900,
        chunk_overlap=150,
        separators=["\n\n", "\n", ".", " ", ""],
    )
    chunks = splitter.split_documents(documents)

    if not chunks:
        return 0

    vector_store = get_vector_store()
    vector_store.add_documents(chunks)
    return len(chunks)


def check_db_has_documents() -> bool:
    """Return True if Chroma collection already has documents."""
    try:
        vector_store = get_vector_store()
        return vector_store._collection.count() > 0
    except Exception:
        return False
