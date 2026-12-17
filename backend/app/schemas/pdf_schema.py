from pydantic import BaseModel, Field


class AskQuestionRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    document_id: str


class DeleteDocumentRequest(BaseModel):

    document_id: str
