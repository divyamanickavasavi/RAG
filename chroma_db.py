
import os
import chromadb

from embeddings import generate_embeddings

# Create a persistent database in the project folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "chroma_storage")

client = chromadb.PersistentClient(path=DB_PATH)

collection = client.get_or_create_collection(
    name="rag_documents"
)


def store_embeddings():

    model, embedded_chunks = generate_embeddings()

    ids = []
    documents = []
    embeddings = []
    metadatas = []

    for i, chunk in enumerate(embedded_chunks):

        metadata = chunk["metadata"]

        chunk_id = (
            f"{metadata['document_name']}_"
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
    print("Total stored chunks:", collection.count())

    return model


def search_chromadb(query, model, top_k=3):

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if collection.count() == 0:
        print("No documents found in the collection.")
        return

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True
    )[0].tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count())
    )

    for i in range(len(results["ids"][0])):

        print(f"\nResult {i + 1}")

        print("Document:", results["metadatas"][0][i]["document_name"])
        print("Page:", results["metadatas"][0][i]["page_number"])
        print("Chunk:", results["metadatas"][0][i]["chunk_number"])
        print("Text:", results["documents"][0][i])
        print("Distance:", round(results["distances"][0][i], 4))

        print("-" * 60)


if __name__ == "__main__":

    model = store_embeddings()

    test_queries = [
        "What are the free Google AI tools?",
        "How can I use Gemini as a personal assistant?",
        "Which AI tool is used for image generation?",
        "What are the features of Google AI tools?",
        "How can Google AI tools help save time?"
    ]

    for query in test_queries:

        print("\nSEARCH QUERY:", query)
        search_chromadb(query, model)
