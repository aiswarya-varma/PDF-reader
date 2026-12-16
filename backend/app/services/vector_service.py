from pathlib import Path

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# Persistent database location
BASE_DIR = Path(__file__).resolve().parent.parent

CHROMA_PATH = BASE_DIR / "storage" / "pdf_reader_data"

# Initialize embedding model
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Initialize vector database
vectorstore = Chroma(
    collection_name="pdf_chunks",
    embedding_function=embeddings,
    persist_directory=str(CHROMA_PATH)
)


def store_chunks(chunks, document_id):
    """
    Generate embeddings and store chunks in ChromaDB.
    """
    from langchain_core.documents import Document
    
    documents = []

    for chunk in chunks:
        doc = Document(
            page_content=chunk["text"],
            metadata={
                "document_id": document_id,
                "page_number": chunk["page_number"],
                "chunk_index": chunk["chunk_index"]
            }
        )

        documents.append(doc)

    vectorstore.add_documents(documents)

    return True


def search_chunks(document_id, query, k=5):
    """
    Search for relevant PDF chunks.
    """

    results = vectorstore.similarity_search(
        query=query,
        k=k,
        filter={
            "document_id": document_id
        }
    )

    return results


def delete_document(document_id):

    vectorstore.delete(
        where={
            "document_id": document_id
        }
    )