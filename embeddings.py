
import os
from document_ingestion import extract_and_chunk_pdf
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
pdf_path = os.path.join(BASE_DIR, "sample.pdf")

model_name = "sentence-transformers/all-MiniLM-L6-v2"



def generate_embeddings():

    all_chunks = extract_and_chunk_pdf(
        pdf_path,
        chunk_size=500,
        chunk_overlap=100
    )

    print("PDF extraction completed!")
    print("Total chunks:", len(all_chunks))

    if not all_chunks:
        raise ValueError("No extractable text found in the PDF.")

    print("\nLoading embedding model...")
    model = SentenceTransformer(model_name)

    texts = [chunk["text"] for chunk in all_chunks]

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        show_progress_bar=True
    )

    print("\nNumber of embeddings:", len(embeddings))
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
