
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DOCUMENTS_DIR = BASE_DIR / "rag" / "documents"
VECTOR_DB_DIR = BASE_DIR / "rag" / "vectorstore"

# Create directories if missing
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)

# Load local embedding model
print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

# Connect to persistent ChromaDB
client = chromadb.PersistentClient(path=str(VECTOR_DB_DIR))

collection = client.get_or_create_collection(
    name="digital_time_machine"
)


# Read PDF or TXT files
def load_document(file_path):
    file_path = Path(file_path)

    if file_path.suffix.lower() == ".pdf":
        reader = PdfReader(str(file_path))
        text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )
        return text

    if file_path.suffix.lower() == ".txt":
        return file_path.read_text(encoding="utf-8")

    raise ValueError("Only PDF and TXT files are supported.")


# Split text into chunks
def split_text(text, chunk_size=500, overlap=50):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


# Process and store documents
def ingest_document(file_path):
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(file_path)

    text = load_document(file_path)

    if not text.strip():
        raise ValueError("Document contains no extractable text.")

    chunks = split_text(text)

    embeddings = model.encode(chunks).tolist()

    ids = [
        f"{file_path.stem}_{i}"
        for i in range(len(chunks))
    ]

    metadatas = [
        {
            "source": file_path.name,
            "chunk_number": i
        }
        for i in range(len(chunks))
    ]

    # Upsert avoids duplicate IDs when re-ingesting
    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )


    return len(chunks)


if __name__ == "__main__":
    files = list(DOCUMENTS_DIR.glob("*.pdf"))
    files += list(DOCUMENTS_DIR.glob("*.txt"))

    if not files:
        print("No PDF or TXT files found.")
        print("Add a document to:", DOCUMENTS_DIR)
    else:
        for file_path in files:
            count = ingest_document(file_path)
            print(f"{file_path.name}: {count} chunks stored.")

        print("Document ingestion completed!")
