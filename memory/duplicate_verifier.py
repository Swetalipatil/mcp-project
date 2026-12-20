
import json
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from database.memory_db import get_memory_by_id
from memory.semantic_duplicate_detector import detect_semantic_duplicates


# Load environment variables
load_dotenv()


# Initialize LLM
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)


def verify_memory_pair(memory1, memory2, similarity):

    prompt = f"""
You are an intelligent memory duplicate detection system.

Compare the following two memories.

MEMORY 1:
Title: {memory1['title']}
Content: {memory1['content']}
Date: {memory1.get('event_date') or memory1.get('created_at')}

MEMORY 2:
Title: {memory2['title']}
Content: {memory2['content']}
Date: {memory2.get('event_date') or memory2.get('created_at')}

Semantic similarity score: {similarity}%

Classify the memories into exactly one category:

1. Exact duplicate
2. Semantic duplicate
3. Related memory
4. Different memory

Give one recommendation:

1. Keep one
2. Preserve both
3. Review manually

Rules:
- Same information with different wording: Semantic duplicate.
- Same information and same wording: Exact duplicate.
- Related topic but different achievements or events: Related memory.
- Unrelated information: Different memory.
- Do not recommend merging different events or achievements.

Return ONLY valid JSON in this format:

{{
    "classification": "Semantic duplicate",
    "reason": "Both memories describe the same information.",
    "recommendation": "Keep one",
    "confidence": 90
}}
"""

    try:
        response = llm.invoke(prompt)

        result_text = response.content.strip()

        # Remove Markdown JSON formatting if present
        if result_text.startswith("```"):
            result_text = result_text.replace("```json", "")
            result_text = result_text.replace("```", "").strip()

        result = json.loads(result_text)

        return {
            "classification": result.get(
                "classification", "Review manually"
            ),
            "reason": result.get(
                "reason", "No reason provided."
            ),
            "recommendation": result.get(
                "recommendation", "Review manually"
            ),
            "confidence": result.get("confidence", 0)
        }

    except Exception as error:
        print("LLM verification error:", error)

        return {
            "classification": "Review manually",
            "reason": "Could not verify this pair automatically.",
            "recommendation": "Review manually",
            "confidence": 0
        }


def run_duplicate_verification(threshold=60):

    print("\nStarting duplicate verification...")

    # Step 1: Get all semantic similarity pairs
    candidates = detect_semantic_duplicates()

    print("\n===== DIAGNOSTIC REPORT =====")

    print("All pairs returned:", len(candidates))

    # Step 2: Filter pairs using similarity threshold
    filtered_candidates = [
        item
        for item in candidates
        if item["similarity"] >= threshold
    ]

    print(
        "Pairs with similarity >= threshold:",
        len(filtered_candidates)
    )

    print("Similarity threshold:", threshold, "%")

    # Step 3: Verify each candidate using LLM
    verified_results = []

    for index, item in enumerate(filtered_candidates, start=1):

        print(f"\nVerifying pair {index}/{len(filtered_candidates)}...")

        memory1 = get_memory_by_id(item["id_1"])
        memory2 = get_memory_by_id(item["id_2"])

        if not memory1 or not memory2:
            print("Memory not found. Skipping pair.")
            continue

        result = verify_memory_pair(
            memory1,
            memory2,
            item["similarity"]
        )

        result["id_1"] = item["id_1"]
        result["title_1"] = item["title_1"]
        result["id_2"] = item["id_2"]
        result["title_2"] = item["title_2"]
        result["similarity"] = item["similarity"]

        verified_results.append(result)

        # Step 4: Display verification result
        print("\n--------------------------------")
        print("Memory 1:", memory1["id"], memory1["title"])
        print("Memory 2:", memory2["id"], memory2["title"])
        print("Similarity:", item["similarity"], "%")
        print("Classification:", result["classification"])
        print("Reason:", result["reason"])
        print("Recommendation:", result["recommendation"])
        print("Confidence:", result["confidence"], "%")

    # Step 5: Final summary
    print("\n===== VERIFICATION SUMMARY =====")

    print("Total pairs compared:", len(candidates))
    print("Candidate pairs:", len(filtered_candidates))
    print("Successfully verified:", len(verified_results))

    print("\nClassification summary:")

    for category in [
        "Exact duplicate",
        "Semantic duplicate",
        "Related memory",
        "Different memory",
        "Review manually"
    ]:
        count = sum(
            1 for item in verified_results
            if item["classification"] == category
        )

        print(f"{category}: {count}")

    print("\nVerification completed.")

    return verified_results


if __name__ == "__main__":

    results = run_duplicate_verification(threshold=60)
