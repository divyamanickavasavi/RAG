
import os
import chromadb

from embeddings import generate_embeddings, get_embedding_model


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "chroma_storage")

client = chromadb.PersistentClient(path=DB_PATH)

collection = client.get_or_create_collection(
    name="rag_documents"
)


def store_embeddings(pdf_path, document_id):

    model, embedded_chunks = generate_embeddings(pdf_path)

    if not embedded_chunks:
        raise ValueError("No chunks available to store.")

    ids = []
    documents = []
    embeddings = []
    metadatas = []

    for i, chunk in enumerate(embedded_chunks):

        metadata = chunk["metadata"].copy()

        metadata["document_id"] = document_id

        chunk_id = (
            f"{document_id}_"
            f"page_{metadata['page_number']}_"
            f"chunk_{metadata['chunk_number']}"
        )

        ids.append(chunk_id)
        documents.append(chunk["text"])
        embeddings.append(chunk["embedding"].tolist())
        metadatas.append(metadata)

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print("\nEmbeddings stored successfully!")
    print("Document ID:", document_id)
    print("Stored chunks:", len(ids))

    return model


def search_chromadb(query, model, document_id, top_k=3):

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True
    )[0].tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where={"document_id": document_id}
    )

    retrieved_chunks = []

    if not results["ids"] or not results["ids"][0]:
        return []

    for i in range(len(results["ids"][0])):

        chunk = {
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i]
        }

        retrieved_chunks.append(chunk)

    return retrieved_chunks


if __name__ == "__main__":

    pdf_path = os.path.join(BASE_DIR, "sample.pdf")
    document_id = "sample_document"

    model = store_embeddings(pdf_path, document_id)

    test_queries = [
        "What are the free Google AI tools?",
        "How can I use Gemini as a personal assistant?",
        "Which AI tool is used for image generation?",
        "What are the features of Google AI tools?",
        "How can Google AI tools help save time?"
    ]

    for query in test_queries:

        print("\n" + "=" * 60)
        print("QUESTION:", query)

        retrieved_chunks = search_chromadb(
            query,
            model,
            document_id,
            top_k=3
        )

        print("Retrieved chunks:", len(retrieved_chunks))

        for chunk in retrieved_chunks:
            print("Source page:", chunk["metadata"]["page_number"])

        print("=" * 60)
