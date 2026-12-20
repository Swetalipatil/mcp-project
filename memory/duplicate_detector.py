
from difflib import SequenceMatcher
from database.memory_db import get_all_memories


def normalize(text):
    return " ".join(str(text or "").lower().split())
def similarity(text1, text2):
    text1 = normalize(text1)
    text2 = normalize(text2)

    if not text1 or not text2:
        return 0

    return SequenceMatcher(None, text1, text2).ratio()


def word_similarity(text1, text2):
    words1 = set(normalize(text1).split())
    words2 = set(normalize(text2).split())

    if not words1 or not words2:
        return 0

    return len(words1 & words2) / len(words1 | words2)


def detect_duplicates(threshold=0.75):

    memories = get_all_memories()
    duplicates = []

    for i in range(len(memories)):
        for j in range(i + 1, len(memories)):

            m1 = memories[i]
            m2 = memories[j]

            title_score = similarity(
                m1["title"], m2["title"]
            )

            content_score = similarity(
                m1["content"], m2["content"]
            )

            combined1 = m1["title"] + " " + m1["content"]
            combined2 = m2["title"] + " " + m2["content"]

            word_score = word_similarity(
                combined1, combined2
            )

            final_score = max(
                title_score,
                content_score,
                word_score
            )

            if final_score >= threshold:
                duplicates.append({
                    "id_1": m1["id"],
                    "title_1": m1["title"],
                    "id_2": m2["id"],
                    "title_2": m2["title"],
                    "similarity": round(final_score * 100, 2)
                })

    return duplicates


if __name__ == "__main__":

    results = detect_duplicates()

    print("\n===== DUPLICATE MEMORY REPORT =====")

    if not results:
        print("No similar memories found.")

    for item in results:
        print("\nMemory 1:", item["id_1"], item["title_1"])
        print("Memory 2:", item["id_2"], item["title_2"])
        print("Similarity:", str(item["similarity"]) + "%")

    print("\nTotal similar pairs:", len(results))
