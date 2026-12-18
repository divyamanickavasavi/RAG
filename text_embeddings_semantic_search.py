
import os
import pymupdf
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


# Configuration
pdf_path = "/sample.pdf"
chunk_size = 500
chunk_overlap = 100
model_name = "sentence-transformers/all-MiniLM-L6-v2"


# Validate configuration
if chunk_size <= 0:
    raise ValueError("Chunk size must be greater than zero.")

if chunk_overlap < 0 or chunk_overlap >= chunk_size:
    raise ValueError("Invalid chunk overlap.")

if not os.path.isfile(pdf_path):
    raise FileNotFoundError(f"PDF file not found: {pdf_path}")


# Step 1: PDF extraction and chunking
all_chunks = []
document_name = os.path.basename(pdf_path)

try:
    with pymupdf.open(pdf_path) as document:

        if not document.is_pdf:
            raise ValueError("The provided file is not a valid PDF.")

        for page_number, page in enumerate(document, start=1):

            text = page.get_text("text")
            text = "\n".join(
                line.strip() for line in text.splitlines()
            )

            if not text.strip():
                continue

            start = 0
            chunk_number = 1

            while start < len(text):
                chunk = text[start:start + chunk_size]

                all_chunks.append({
                    "text": chunk,
                    "metadata": {
                        "document_name": document_name,
                        "page_number": page_number,
                        "chunk_number": chunk_number
                    }
                })

                chunk_number += 1
                start += chunk_size - chunk_overlap

except (pymupdf.FileDataError, PermissionError) as error:
    raise RuntimeError(f"Unable to read PDF: {error}") from error

print("PDF extraction completed!")
print("Total chunks:", len(all_chunks))

if not all_chunks:
    raise ValueError("No extractable text found in the PDF.")


# Step 2: Load embedding model
print("\nLoading embedding model...")

model = SentenceTransformer(model_name)


# Step 3: Generate embeddings
texts = [chunk["text"] for chunk in all_chunks]

embeddings = model.encode(
    texts,
    convert_to_numpy=True,
    show_progress_bar=True
)

print("\nNumber of embeddings:", len(embeddings))
print("Embedding dimensions:", embeddings.shape)


# Step 4: Store text, embeddings, and metadata
embedded_chunks = []

for i, chunk in enumerate(all_chunks):
    embedded_chunks.append({
        "text": chunk["text"],
        "embedding": embeddings[i],
        "metadata": chunk["metadata"]
    })


# Step 5: Semantic search
def semantic_search(query, top_k=3):

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True
    )

    similarities = cosine_similarity(
        query_embedding,
        embeddings
    )[0]

    top_indices = similarities.argsort()[-top_k:][::-1]

    for rank, index in enumerate(top_indices, start=1):

        chunk = embedded_chunks[index]
        metadata = chunk["metadata"]

        print(f"\nResult {rank}")
        print("Similarity:", round(float(similarities[index]), 4))
        print("Document:", metadata["document_name"])
        print("Page:", metadata["page_number"])
        print("Chunk:", metadata["chunk_number"])
        print("Text:", chunk["text"][:500])
        print("-" * 60)


# Step 6: Test queries
test_queries = [
    "What are the free Google AI tools?",
    "How can I use Gemini as a personal assistant?",
    "Which AI tool is used for image generation?",
    "What are the features of Google AI tools?",
    "How can Google AI tools help save time?"
]

for query in test_queries:
    print("\n\nSEARCH QUERY:", query)
    semantic_search(query)
