from app.services.vector_service import search_chunks


def retrieve_chunks(
    query: str,
    document_id: str,
    k: int = 5
):
    """
    Retrieve relevant chunks for a user question.
    """

    results = search_chunks(
        document_id=document_id,
        query=query,
        k=k
    )

    retrieved_chunks = []

    for doc in results:

        retrieved_chunks.append({
            "content": doc.page_content,
            "document_id": doc.metadata.get("document_id"),
            "filename": doc.metadata.get("filename"),
            "page_number": doc.metadata.get("page_number"),
            "chunk_index": doc.metadata.get("chunk_index")
        })

    return retrieved_chunks
