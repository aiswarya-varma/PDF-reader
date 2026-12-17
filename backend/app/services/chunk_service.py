from langchain_text_splitters import RecursiveCharacterTextSplitter

def create_chunk(pages, chunk_size, overlap):

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than 0.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and less than the chunk size."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        separators=["\n\n", "\n", " ", ""],
        length_function=len,
    )

    chunks = []
    chunk_index = 0

    for page in pages:

        text = page["text"]
        page_number = page["page_number"]

        if not text or not text.strip():
            continue  # Skip empty pages

        page_chunks = splitter.split_text(text)

        for chunk in page_chunks:

            chunks.append({
                "page_number": page_number,
                "chunk_index": chunk_index,
                "text": chunk
            })

            chunk_index += 1

    return chunks
