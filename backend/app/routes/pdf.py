import uuid

from fastapi import (
    APIRouter,
    HTTPException,
    UploadFile,
    File
)

from starlette.concurrency import run_in_threadpool

from app.services.pdf_service import extract_text_from_pdf
from app.services.chunk_service import create_chunk
from app.services.vector_service import (
    store_chunks,
    delete_document
)
from app.services.rag_service import ask_question

from app.schemas.pdf_schema import AskQuestionRequest


router = APIRouter()

MAX_FILE_SIZE_BYTES = 2 * 1024 * 1024  # Maximum file size in megabytes

@router.post("/upload-pdf")
async def upload_pdf(
    file: UploadFile = File(...)
):
    """
    Upload PDF, extract text, create chunks
    and store embeddings in ChromaDB.
    """

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Please upload a PDF."
        )

    try:

        pdf = await file.read()

        if not pdf:
            raise HTTPException(
                status_code=400,
                detail="Empty PDF file."
            )

        if len(pdf) > MAX_FILE_SIZE_BYTES:
            raise HTTPException(
                status_code=400,
                detail="PDF file exceeds the 2 MB limit."
            )

        if not pdf.startswith(b"%PDF"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file."
            )

        # Generate unique document ID
        document_id = str(uuid.uuid4())

        # Extract PDF content
        pages = await run_in_threadpool(
            extract_text_from_pdf,
            pdf
        )

        # Create chunks
        chunks = await run_in_threadpool(
            create_chunk,
            pages,
            chunk_size=500,
            overlap=100
        )

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No readable content found in PDF."
            )

        # Generate embeddings and store in ChromaDB
        await run_in_threadpool(
            store_chunks,
            chunks,
            document_id,
            file.filename
        )

        return {
            "document_id": document_id,
            "filename": file.filename,
            "total_pages": len(pages),
            "total_chunks": len(chunks),
            "message": "PDF uploaded successfully."
        }

    except HTTPException:
        raise

    except ValueError as ve:
        raise HTTPException(
            status_code=400,
            detail=str(ve)
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while processing the PDF: {str(e)}"
        )

    finally:
        await file.close()


@router.post("/ask")
async def ask_pdf_question(
    request: AskQuestionRequest
):
    """
    Ask a question about an uploaded PDF.
    """

    try:

        result = await ask_question(
            question=request.question,
            document_id=request.document_id
        )

        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to process your question: {str(e)}"
        )


@router.delete("/{document_id}")
async def remove_pdf(document_id: str):
    """
    Delete all chunks associated with a PDF.
    """

    try:

        await run_in_threadpool(
            delete_document,
            document_id
        )

        return {
            "message": "PDF data deleted successfully.",
            "document_id": document_id
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to delete PDF data."
        )
