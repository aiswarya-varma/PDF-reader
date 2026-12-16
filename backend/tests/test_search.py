from app.services.vector_service import search_chunks


def test_search():

    document_id = "14e43649-c892-450c-bb43-9cfd75307035"

    query = "How to let models manage their own context?"

    results = search_chunks(
        document_id=document_id,
        query=query,
        k=5
    )

    print("\n========== SEARCH RESULTS ==========")

    for i, result in enumerate(results):

        print(f"\nResult {i + 1}")
        print("Text:", result.page_content)
        print("Page:", result.metadata["page_number"])
        print("Chunk:", result.metadata["chunk_index"])

    print("\n====================================")


if __name__ == "__main__":
    test_search()