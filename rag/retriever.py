from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

# 1. PROJECT PATHS
BASE_DIR = Path(__file__).resolve().parent.parent
VECTOR_DB_DIR = BASE_DIR / "rag" / "vectorstore"

# 2. LOAD EMBEDDING MODEL
print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

# 3. CONNECT TO CHROMADB
client = chromadb.PersistentClient(
    path=str(VECTOR_DB_DIR)
)
collection = client.get_or_create_collection(
    name="digital_time_machine"
)

# 4. SEARCH DOCUMENTS
def search_documents(question, top_k=3):

    if not question.strip():

        return {
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]]
        }

    total_documents = collection.count()

    if total_documents == 0:

        return {
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]]
        }
    # Convert question into embedding
    question_embedding = model.encode(
        [question]
    ).tolist()

    # Search ChromaDB
    results = collection.query(
        query_embeddings=question_embedding,
        n_results=min(top_k, total_documents),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    return results

# 5. PREPARE RAG CONTEXT
def retrieve_context(question, top_k=3):

    results = search_documents(
        question,
        top_k
    )

    documents = results.get(
        "documents", [[]]
    )[0]

    metadatas = results.get(
        "metadatas", [[]]
    )[0]

    context_parts = []

    sources = []

    for document, metadata in zip(
        documents,
        metadatas
    ):

        source = metadata.get(
            "source",
            "Unknown"
        )

        chunk_number = metadata.get(
            "chunk_number",
            -1
        )

        context_parts.append(
            f"Source: {source}\n"
            f"Chunk: {chunk_number}\n"
            f"Content: {document}"
        )

        sources.append({
            "source": source,
            "chunk_number": chunk_number
        })

    context = "\n\n".join(context_parts)

    return {
        "question": question,
        "context": context,
        "sources": sources,
        "total_results": len(documents)
    }

# 6. CONVERSATIONAL RAG RETRIEVAL
def conversational_retrieve(
    question,
    conversation_context="",
    top_k=3
):

    """
    Retrieve relevant documents using
    current question and previous conversation.

    Example:

    Previous question:
    What is ChromaDB?

    Current question:
    Why do we use it?

    Resolved question supplied by Claude:
    Why do we use ChromaDB?
    """

    if not question.strip():

        return {
            "question": question,
            "search_query": "",
            "context": "",
            "sources": [],
            "total_results": 0
        }

    # Combine conversation context and question
    if conversation_context.strip():

        search_query = (
            conversation_context.strip()
            + "\n"
            + question.strip()
        )

    else:

        search_query = question.strip()

    # Retrieve relevant documents
    result = retrieve_context(
        search_query,
        top_k
    )

    return {
        "question": question,
        "search_query": search_query,
        "context": result["context"],
        "sources": result["sources"],
        "total_results": result["total_results"]
    }

# 7. TEST NORMAL RAG
if __name__ == "__main__":

    question = input(
        "Ask your question: "
    )

    result = retrieve_context(question)

    print("\nQUESTION:")
    print(result["question"])

    print("\nRETRIEVED CONTEXT:")
    print(result["context"])

    print("\nSOURCES:")

    for source in result["sources"]:

        print(source)

