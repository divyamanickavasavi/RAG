
import os
from document_ingestion import extract_and_chunk_pdf
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

model_name = "sentence-transformers/all-MiniLM-L6-v2"

_model = None


def get_embedding_model():

    global _model

    if _model is None:
        print("Loading embedding model...")
        _model = SentenceTransformer(model_name)

    return _model


def generate_embeddings(pdf_path=None):

    if pdf_path is None:
        pdf_path = os.path.join(BASE_DIR, "sample.pdf")

    if not os.path.isfile(pdf_path):
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    all_chunks = extract_and_chunk_pdf(
        pdf_path,
        chunk_size=500,
        chunk_overlap=100
    )

    print("PDF extraction completed!")
    print("Total chunks:", len(all_chunks))

    if not all_chunks:
        raise ValueError("No extractable text found in the PDF.")

    model = get_embedding_model()

    texts = [chunk["text"] for chunk in all_chunks]

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        show_progress_bar=True
    )

    print("Number of embeddings:", len(embeddings))
    print("Embedding dimensions:", embeddings.shape)

    embedded_chunks = []

    for i, chunk in enumerate(all_chunks):

        embedded_chunks.append({
            "text": chunk["text"],
            "embedding": embeddings[i],
            "metadata": chunk["metadata"]
        })

    return model, embedded_chunks


def semantic_search(query, model, embedded_chunks, top_k=3):

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    if not embedded_chunks:
        return []

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True
    )

    embeddings = [
        chunk["embedding"] for chunk in embedded_chunks
    ]

    similarities = cosine_similarity(
        query_embedding,
        embeddings
    )[0]

    top_indices = similarities.argsort()[-top_k:][::-1]

    results = []

    for rank, index in enumerate(top_indices, start=1):

        chunk = embedded_chunks[index]
        metadata = chunk["metadata"]

        result = {
            "text": chunk["text"],
            "metadata": metadata,
            "similarity": float(similarities[index])
        }

        results.append(result)

        print(f"\nResult {rank}")
        print("Similarity:", round(float(similarities[index]), 4))
        print("Document:", metadata["document_name"])
        print("Page:", metadata["page_number"])
        print("Chunk:", metadata["chunk_number"])
        print("Text:", chunk["text"][:500])
        print("-" * 60)

    return results


if __name__ == "__main__":

    model, embedded_chunks = generate_embeddings()

    test_queries = [
        "What are the free Google AI tools?",
        "How can I use Gemini as a personal assistant?",
        "Which AI tool is used for image generation?",
        "What are the features of Google AI tools?",
        "How can Google AI tools help save time?"
    ]

    for query in test_queries:

        print("\n\nSEARCH QUERY:", query)

        semantic_search(
            query,
            model,
            embedded_chunks
        )
