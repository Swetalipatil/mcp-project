
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from database.memory_db import get_all_memories

load_dotenv()


def detect_semantic_duplicates():

    memories = get_all_memories()

    if len(memories) < 2:
        print("Not enough memories to compare.")
        return []

    embeddings_model = OpenAIEmbeddings(
        model="text-embedding-3-small"
    )

    texts = [
        f"{m['title']}. {m['content']}"
        for m in memories
    ]

    print("Generating embeddings...")

    vectors = embeddings_model.embed_documents(texts)

    results = []

    for i in range(len(memories)):
        for j in range(i + 1, len(memories)):

            vector1 = vectors[i]
            vector2 = vectors[j]

            dot_product = sum(
                a * b for a, b in zip(vector1, vector2)
            )

            norm1 = sum(a * a for a in vector1) ** 0.5
            norm2 = sum(b * b for b in vector2) ** 0.5

            if norm1 == 0 or norm2 == 0:
                continue

            score = dot_product / (norm1 * norm2)

            results.append({
                "id_1": memories[i]["id"],
                "title_1": memories[i]["title"],
                "id_2": memories[j]["id"],
                "title_2": memories[j]["title"],
                "similarity": round(score * 100, 2)
            })

    # Highest similarity first
    results.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    return results


if __name__ == "__main__":

    results = detect_semantic_duplicates()

    print("\n===== SEMANTIC SIMILARITY REPORT =====")

    for item in results:

        print("\nMemory 1:",
              item["id_1"],
              item["title_1"])

        print("Memory 2:",
              item["id_2"],
              item["title_2"])

        print("Semantic similarity:",
              item["similarity"], "%")

    print("\nTotal compared pairs:", len(results))
