from pathlib import Path

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document


# Persistent database location
BASE_DIR = Path(__file__).resolve().parent.parent

CHROMA_PATH = BASE_DIR / "storage" / "pdf_reader_data"

CHROMA_PATH.mkdir(
    parents=True,
    exist_ok=True
)


# Initialize embedding model
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# Initialize ChromaDB
vectorstore = Chroma(
    collection_name="pdf_chunks",
    embedding_function=embeddings,
    persist_directory=str(CHROMA_PATH)
)


def store_chunks(chunks, document_id, filename):
    """
    Generate embeddings and store PDF chunks in ChromaDB.
    """

    # Remove existing chunks if this document is re-uploaded
    delete_document(document_id)

    documents = []
    ids = []

    for chunk in chunks:

        doc = Document(
            page_content=chunk["text"],
            metadata={
                "document_id": document_id,
                "filename": filename,
                "page_number": chunk["page_number"],
                "chunk_index": chunk["chunk_index"]
            }
        )

        documents.append(doc)

        ids.append(
            f"{document_id}_{chunk['chunk_index']}"
        )

    # Validate IDs before inserting
    if len(ids) != len(set(ids)):
        raise ValueError(
            "Duplicate chunk IDs detected during PDF processing."
        )

    if documents:

        vectorstore.add_documents(
            documents=documents,
            ids=ids
        )

    return True


def search_chunks(document_id, query, k=5):
    """
    Retrieve relevant chunks from a particular PDF.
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
    """
    Delete all chunks associated with a PDF.
    """

    vectorstore.delete(
        where={
            "document_id": document_id
        }
    )


def get_document_chunks_count(document_id):
    """
    Return the number of stored chunks for a PDF.
    """

    results = vectorstore.get(
        where={
            "document_id": document_id
        },
        include=[]
    )

    return len(results["ids"])
