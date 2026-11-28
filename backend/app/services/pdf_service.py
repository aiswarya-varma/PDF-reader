import pymupdf # PyMuPDF

def extract_text_from_pdf(pdf):
    """
    Extracts text from a PDF file using PyMuPDF (fitz).
    
    Args:
        pdf (bytes): The PDF file content in bytes.
        
    Returns:
        list: A list of dictionaries containing page numbers and extracted text.
    """

    pages = []

    # Open the PDF from bytes
    doc = pymupdf.open(stream=pdf, filetype="pdf")

    try:
        # Check if the PDF is encrypted
        if doc.is_encrypted:
            # Attempt to decrypt the PDF with an empty password
            if not doc.authenticate(""):
                return "Error: The PDF is encrypted and cannot be processed."

        if doc.needs_pass:
            return "Error: The PDF requires a password and cannot be processed."

        for page_index, page in enumerate(doc):
            # Extract text from the page
            text = page.get_text()

            page_data = {
                "page_number": page_index + 1,
                "text": text
            }

            pages.append(page_data)

        return pages

    finally:
        # Close the document
        doc.close()
