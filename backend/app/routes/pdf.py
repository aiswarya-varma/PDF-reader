import uuid

from fastapi import APIRouter, HTTPException, UploadFile, File
from starlette.concurrency import run_in_threadpool

from app.services.pdf_service import extract_text_from_pdf
from app.services.chunk_service import create_chunk
from app.services.vector_service import store_chunks

router = APIRouter()

MAX_FILE_SIZE_MB = 2 * 1024 * 1024  # Maximum file size in megabytes

@router.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Endpoint to upload a PDF file.
    """
    if not file or not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail={"error": "Invalid file type. Please upload a PDF file."})

    pdf = await file.read()

    if not pdf:
        raise HTTPException(status_code=400, detail={"error": "Empty file. Please upload a valid PDF file."})

    if len(pdf) > MAX_FILE_SIZE_MB:  # 2 MB limit
        raise HTTPException(status_code=400, detail={"error": "File size exceeds the limit of 2 MB."})

    if not pdf.startswith(b'%PDF'):
        raise HTTPException(status_code=400, detail={"error": "Invalid PDF file. Please upload a valid PDF file."})

    try:
        document_id = str(uuid.uuid4())
        
        # Use run_in_threadpool to call the blocking function in a separate thread
        pages = await run_in_threadpool(extract_text_from_pdf, pdf)

        chunks = await run_in_threadpool(create_chunk, pages, chunk_size=500, overlap=100)

        await run_in_threadpool(
            store_chunks,
            chunks,
            document_id
        )

        return {
            "document_id": document_id,
            "filename": file.filename,
            "total_pages": len(pages),
            "total_chunks": len(chunks),
            "chunks": chunks
        }
    except ValueError as ve:
        raise HTTPException(status_code=400, detail={"error": str(ve)})
    
    except Exception as e:
        raise HTTPException(status_code=500, detail={"error": f"An error occurred while processing the PDF: {str(e)}"})

    finally:
        await file.close()  # Ensure the file is closed after processing

