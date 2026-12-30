import os
import uuid
import json
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from chroma_db import store_embeddings, search_chromadb
from embeddings import get_embedding_model
from groq_integration import generate_answer


BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "backend" / "uploads"
REGISTRY_FILE = UPLOAD_DIR / "documents.json"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# Load previously uploaded documents
def load_documents():
    if REGISTRY_FILE.exists():
        try:
            with open(REGISTRY_FILE, "r", encoding="utf-8") as f:
                documents = json.load(f)

            # Keep only records whose PDF files still exist
            return {
                doc_id: document
                for doc_id, document in documents.items()
                if Path(document["path"]).is_file()
            }

        except (json.JSONDecodeError, OSError, KeyError, TypeError):
            return {}

    return {}


# Save document information permanently
def save_documents():
    temporary_file = REGISTRY_FILE.with_suffix(".tmp")

    with open(temporary_file, "w", encoding="utf-8") as f:
        json.dump(uploaded_documents, f, indent=4)

    os.replace(temporary_file, REGISTRY_FILE)


uploaded_documents = load_documents()


app = FastAPI(title="RAG PDF Chatbot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    document_id: str
    question: str


@app.get("/")
def home():
    return {"message": "RAG Chatbot API is running!"}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a valid PDF file."
        )

    document_id = str(uuid.uuid4())
    safe_filename = Path(file.filename).name

    file_path = UPLOAD_DIR / f"{document_id}_{safe_filename}"

    try:
        with open(file_path, "wb") as f:
            while True:
                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                f.write(chunk)

        uploaded_documents[document_id] = {
            "filename": safe_filename,
            "path": str(file_path),
            "processed": False
        }

        save_documents()

    except Exception as e:
        file_path.unlink(missing_ok=True)
        uploaded_documents.pop(document_id, None)

        raise HTTPException(
            status_code=500,
            detail=f"Failed to upload PDF: {str(e)}"
        )

    finally:
        await file.close()

    return {
        "message": "PDF uploaded successfully!",
        "document_id": document_id,
        "filename": safe_filename,
        "status": "Uploaded"
    }


@app.post("/process/{document_id}")
def process_document(document_id: str):

    document = uploaded_documents.get(document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Uploaded document not found."
        )

    try:
        store_embeddings(
            pdf_path=document["path"],
            document_id=document_id
        )

        document["processed"] = True
        save_documents()

        return {
            "message": "Document processed successfully!",
            "document_id": document_id,
            "filename": document["filename"],
            "status": "Processed"
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(e)}"
        )


@app.post("/chat")
def chat(request: ChatRequest):

    document = uploaded_documents.get(request.document_id)

    if document is None or not document["processed"]:
        raise HTTPException(
            status_code=400,
            detail="Please upload and process a document first."
        )

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:
        model = get_embedding_model()

        retrieved_chunks = search_chromadb(
            query=request.question,
            model=model,
            document_id=request.document_id,
            top_k=3
        )

        answer = generate_answer(
            request.question,
            retrieved_chunks
        )

        sources = []

        for chunk in retrieved_chunks:
            metadata = chunk["metadata"]

            source = {
                "document": document["filename"],
                "page": metadata["page_number"]
                }

            if source not in sources:
                sources.append(source)

        return {
            "question": request.question,
            "answer": answer,
            "sources": sources
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Chat failed: {str(e)}"
        )