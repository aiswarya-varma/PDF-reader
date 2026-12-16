from app.services.vector_service import vectorstore


def test_chroma_storage():

    data = vectorstore.get(
        include=["documents", "metadatas"]
    )

    print("\n========== CHROMA DATABASE ==========")

    print("Total chunks:", len(data["ids"]))

    for i, (doc, metadata) in enumerate(
        zip(data["documents"], data["metadatas"])
    ):

        print(f"\nChunk {i + 1}")
        print("Text:", doc[:150])
        print("Metadata:", metadata)

    print("\n=====================================")


if __name__ == "__main__":
    test_chroma_storage()