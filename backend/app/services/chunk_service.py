def create_chunk(pages, chunk_size, overlap):
    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than 0.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be non-negative and less than the chunk size.")

    chunks = []

    for page in pages:
        text = page["text"]
        page_number = page["page_number"]

        if not text or not text.strip():
            continue  # Skip empty pages

        start = 0
        chunk_index = 0

        while start < len(text):
            end = start + chunk_size

            chunk = text[start:end].strip()

            if chunk:
                chunks.append({
                    "page_number": page_number,
                    "chunk_index": chunk_index,
                    "text": chunk
                })
                chunk_index += 1

            start += chunk_size - overlap

    return chunks
