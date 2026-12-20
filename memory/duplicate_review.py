
import json
from pathlib import Path

from database.memory_db import get_memory_by_id
from memory.duplicate_verifier import run_duplicate_verification

# File where review decisions will be stored
REPORT_FILE = Path("memory/duplicate_review_results.json")

def save_review_decisions(decisions):
    """Save decisions without modifying the original memory database."""

    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(decisions, file, indent=4, ensure_ascii=False)

    print("\nReview decisions saved successfully.")

def display_memory(memory):
    """Display complete memory details."""

    print("\n--------------------------------")
    print("Memory ID:", memory["id"])
    print("Title:", memory["title"])
    print("Content:", memory["content"])
    print("Category:", memory["category"])
    print("Memory type:", memory.get("memory_type"))
    print("Event date:", memory.get("event_date"))
    print("Created at:", memory.get("created_at"))
    print("Importance:", memory.get("importance"))
    print("Tags:", memory.get("tags"))
    print("Source:", memory.get("source"))
    print("--------------------------------")

def review_duplicate_pair(result, decisions):

    memory1 = get_memory_by_id(result["id_1"])
    memory2 = get_memory_by_id(result["id_2"])

    if not memory1 or not memory2:
        print("One or both memories could not be found.")
        return

    print("\n\n========================================")
    print("DUPLICATE MEMORY REVIEW")
    print("========================================")

    print("Semantic similarity:", result["similarity"], "%")
    print("Classification:", result["classification"])
    print("LLM recommendation:", result["recommendation"])
    print("Reason:", result["reason"])
    print("Confidence:", result["confidence"], "%")

    print("\nMEMORY 1")
    display_memory(memory1)

    print("\nMEMORY 2")
    display_memory(memory2)

    print("\nChoose your decision:")
    print("1. Keep Memory 1")
    print("2. Keep Memory 2")
    print("3. Preserve both memories")
    print("4. Skip and review later")

    while True:

        choice = input("\nEnter your choice (1/2/3/4): ").strip()

        if choice == "1":
            decision = {
                "decision": "keep_one",
                "keep_memory_id": memory1["id"],
                "other_memory_id": memory2["id"],
                "status": "approved_for_manual_merge"
            }
            break

        elif choice == "2":
            decision = {
                "decision": "keep_one",
                "keep_memory_id": memory2["id"],
                "other_memory_id": memory1["id"],
                "status": "approved_for_manual_merge"
            }
            break

        elif choice == "3":
            decision = {
                "decision": "preserve_both",
                "keep_memory_id": None,
                "other_memory_id": None,
                "status": "reviewed"
            }
            break

        elif choice == "4":
            decision = {
                "decision": "skipped",
                "keep_memory_id": None,
                "other_memory_id": None,
                "status": "pending_review"
            }
            break

        else:
            print("Invalid choice. Enter 1, 2, 3, or 4.")

    # Store review details
    review_record = {
        "memory_1_id": memory1["id"],
        "memory_1_title": memory1["title"],
        "memory_2_id": memory2["id"],
        "memory_2_title": memory2["title"],
        "similarity": result["similarity"],
        "classification": result["classification"],
        "llm_recommendation": result["recommendation"],
        "llm_reason": result["reason"],
        "human_decision": decision["decision"],
        "keep_memory_id": decision["keep_memory_id"],
        "other_memory_id": decision["other_memory_id"],
        "status": decision["status"]
    }

    decisions.append(review_record)

    save_review_decisions(decisions)

    print("\nYour decision:", decision["decision"])
    print("Status:", decision["status"])

    print("\nOriginal memories remain unchanged.")


def run_duplicate_review():

    print("\n========================================")
    print("DIGITAL TIME MACHINE AI")
    print("HUMAN-APPROVED DUPLICATE REVIEW")
    print("========================================")

    decisions = []

    # Step 1: Run the existing duplicate verifier
    print("\nRunning semantic duplicate verification...")

    verified_results = run_duplicate_verification(threshold=60)

    if not verified_results:
        print("\nNo candidate pairs available for review.")
        return

    # Step 2: Review each verified pair
    print("\nTotal pairs ready for human review:",
          len(verified_results))

    for index, result in enumerate(verified_results, start=1):

        print(f"\n\nReviewing pair {index}/{len(verified_results)}")

        review_duplicate_pair(result, decisions)
    # Step 3: Final report
    print("\n========================================")
    print("FINAL HUMAN REVIEW SUMMARY")
    print("========================================")

    print("Total reviewed pairs:", len(decisions))

    print(
        "Keep one:",
        sum(1 for d in decisions if d["decision"] == "keep_one")
    )

    print(
        "Preserve both:",
        sum(1 for d in decisions if d["decision"] == "preserve_both")
    )

    print(
        "Skipped:",
        sum(1 for d in decisions if d["decision"] == "skipped")
    )

    print("\nReview report location:", REPORT_FILE)
    print("Original SQLite memories were not modified.")
    print("No memories were deleted or merged.")

    save_review_decisions(decisions)

if __name__ == "__main__":
    try:
        run_duplicate_review()

    except KeyboardInterrupt:
        print("\nReview interrupted by user.")
        print("Any decisions already saved remain in the report.")
