
#!/usr/bin/env python3

"""
Inspect ChromaDB collections for RAG debugging.

Usage:
    python scripts/inspect_chroma.py
    python scripts/inspect_chroma.py --collection my_collection
    python scripts/inspect_chroma.py --samples 10
    python scripts/inspect_chroma.py --all

Expected metadata:
    filename
    page_number (or page)
"""

import argparse
from collections import Counter
from pathlib import Path

import chromadb


# Adjust these defaults to match your project.
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "app" / "storage" / "pdf_reader_data"

DEFAULT_COLLECTION = "pdf_chunks"


def get_args():
    parser = argparse.ArgumentParser(
        description="Inspect ChromaDB collections and RAG chunks."
    )

    parser.add_argument(
        "--path",
        default=DB_PATH,
        help="ChromaDB persistent storage path",
    )

    parser.add_argument(
        "--collection",
        default=DEFAULT_COLLECTION,
        help="Collection to inspect",
    )

    parser.add_argument(
        "--samples",
        type=int,
        default=5,
        help="Number of sample chunks to display",
    )

    parser.add_argument(
        "--all",
        action="store_true",
        help="Display all chunks instead of samples",
    )

    return parser.parse_args()


def get_page_number(metadata):
    return (
        metadata.get("page_number")
        or metadata.get("page")
        or metadata.get("page_num")
        or "N/A"
    )


def inspect_collection(collection, sample_count, show_all=False):

    print("\n" + "=" * 75)
    print(f"COLLECTION: {collection.name}")
    print("=" * 75)

    total = collection.count()

    print(f"\nTotal chunks: {total:,}")

    if total == 0:
        print("\nCollection is empty.")
        return

    # Fetch records without embeddings to keep output manageable.
    records = collection.get(
        include=["documents", "metadatas"]
    )

    ids = records["ids"]
    documents = records["documents"] or []
    metadatas = records["metadatas"] or []

    # --------------------------------------------------
    # 1. CHUNK DISTRIBUTION BY FILENAME
    # --------------------------------------------------

    print("\n" + "-" * 75)
    print("CHUNKS PER FILENAME")
    print("-" * 75)

    filename_counts = Counter()
    missing_filename = 0

    for metadata in metadatas:
        metadata = metadata or {}

        filename = (
            metadata.get("filename")
            or metadata.get("source")
        )

        if filename:
            filename_counts[filename] += 1
        else:
            missing_filename += 1

    for filename, count in filename_counts.most_common():
        print(f"{count:5} chunks | {filename}")

    print(f"\nUnique files: {len(filename_counts)}")

    if missing_filename:
        print(f"WARNING: {missing_filename} chunks have no filename metadata")

    # --------------------------------------------------
    # 2. SAMPLE CHUNKS
    # --------------------------------------------------

    print("\n" + "-" * 75)
    print("SAMPLE CHUNKS")
    print("-" * 75)

    count = total if show_all else min(sample_count, total)

    for i in range(count):
        metadata = metadatas[i] or {}
        document = documents[i] or ""

        filename = (
            metadata.get("filename")
            or metadata.get("source")
            or "UNKNOWN"
        )

        page = get_page_number(metadata)

        print(f"\n[{i + 1}] ID: {ids[i]}")
        print(f"    File: {filename}")
        print(f"    Page: {page}")
        print(f"    Metadata: {metadata}")
        print(f"    Characters: {len(document)}")

        print("\n    Text:")
        print("    " + "-" * 60)

        preview = document if show_all else document[:500]

        for line in preview.splitlines():
            print(f"    {line}")

        if not show_all and len(document) > 500:
            print("    ... [truncated]")

    # --------------------------------------------------
    # 3. DATA QUALITY CHECKS
    # --------------------------------------------------

    print("\n" + "-" * 75)
    print("DATA QUALITY CHECKS")
    print("-" * 75)

    missing_pages = 0
    empty_documents = 0

    for metadata, document in zip(metadatas, documents):
        metadata = metadata or {}

        if get_page_number(metadata) == "N/A":
            missing_pages += 1

        if not document or not document.strip():
            empty_documents += 1

    print(f"Chunks missing page number: {missing_pages}")
    print(f"Empty documents: {empty_documents}")
    print(f"Chunks missing filename: {missing_filename}")

    print("\n" + "=" * 75)
    print("INSPECTION COMPLETE")
    print("=" * 75)


def main():

    args = get_args()

    db_path = Path(args.path)

    if not db_path.exists():
        print(f"ERROR: ChromaDB path does not exist: {db_path}")
        return

    client = chromadb.PersistentClient(
        path=str(db_path)
    )

    collections = client.list_collections()

    print("\nCHROMADB INSPECTOR")
    print(f"Database path: {db_path.resolve()}")

    if not collections:
        print("\nNo collections found.")
        return

    print("\nAvailable collections:")

    for collection in collections:
        print(f"  - {collection.name} ({collection.count()} chunks)")

    try:
        collection = client.get_collection(
            name=args.collection
        )
    except Exception:
        print(
            f"\nERROR: Collection '{args.collection}' not found."
        )
        return

    inspect_collection(
        collection,
        sample_count=args.samples,
        show_all=args.all,
    )


if __name__ == "__main__":
    main()
