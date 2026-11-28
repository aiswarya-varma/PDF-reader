from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import pdf

app = FastAPI(
    title="My PDF Reader Application",
    description="An application to read and process PDF files.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pdf.router, prefix="/api/pdf", tags=["PDF Reader"])

@app.get("/")
async def root():
    return {"message": "Welcome to the My PDF Reader Application API!"}