# RAG Project

This project implements a Retrieval-Augmented Generation (RAG) system that allows users to upload PDF documents and ask questions based on their content.

## Tasks Completed

### 1. Document Ingestion and Text Chunking
- Extracted text from PDF files using PyMuPDF.
- Implemented page-wise text extraction.
- Split text into chunks using chunk size 500 and overlap 100.
- Stored document name, page number, and chunk number as metadata.

### 2. Text Embeddings and Semantic Search
- Used the `all-MiniLM-L6-v2` model to generate text embeddings.
- Generated 384-dimensional vectors.
- Implemented semantic search using cosine similarity.
- Retrieved the top 3 relevant chunks for a query.

### 3. ChromaDB Integration
- Created a persistent ChromaDB collection.
- Stored text chunks, embeddings, and metadata.
- Implemented similarity search using ChromaDB.
- Tested retrieval using multiple questions.
- Verified data persistence after restarting.

### 4. Groq Integration
- Integrated Groq for AI-generated answers.
- Used retrieved document chunks as context.
- Implemented no-answer handling when information is unavailable.
- Included document names and source page references.

### 5. React UI and FastAPI Backend
- Created a React frontend for PDF uploads.
- Implemented PDF processing through FastAPI.
- Added a chat interface for asking questions.
- Displayed AI answers with source page references.
- Added chat history and Clear Chat functionality.
- Implemented document-specific retrieval to prevent mixing content from different PDFs.
- Added persistent document information storage.

## Technologies Used
- Python
- React
- FastAPI
- PyMuPDF
- Sentence Transformers
- Scikit-learn
- ChromaDB
- Groq
- JavaScript

## How to Run

### 1. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the backend

```bash
python -m uvicorn backend.main:app --reload
```

### 3. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL displayed by Vite in your browser.

## Project Structure

```text
RAG concepts/
├── backend/
│   ├── main.py
│   └── uploads/
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── chroma_storage/
├── document_ingestion.py
├── embeddings.py
├── chroma_db.py
├── groq_integration.py
├── requirements.txt
├── sample.pdf
├── .env
└── README.md
```