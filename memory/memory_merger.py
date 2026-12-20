
import json
from pathlib import Path

REPORT_FILE = Path("memory/duplicate_review_results.json")


def load_review_decisions():

    if not REPORT_FILE.exists():
        print("Review report not found.")
        return []

    with open(REPORT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def preview_approved_merges():

    decisions = load_review_decisions()

    if not decisions:
        print("No review decisions found.")
        return

    approved = [
        item for item in decisions
        if item["human_decision"] == "keep_one"
        and item["status"] == "approved_for_manual_merge"
    ]

    preserved = [
        item for item in decisions
        if item["human_decision"] == "preserve_both"
    ]

    skipped = [
        item for item in decisions
        if item["human_decision"] == "skipped"
    ]

    print("\n===== MEMORY MERGE PREVIEW =====")

    print("Total reviewed pairs:", len(decisions))
    print("Approved for merge:", len(approved))
    print("Preserve both:", len(preserved))
    print("Skipped:", len(skipped))

    if not approved:
        print("\nNo approved merges found.")
        print("Your database will remain unchanged.")
        return

    print("\n===== APPROVED MERGES =====")

    for item in approved:

        print("\nMemory to keep:", item["keep_memory_id"])
        print("Memory selected for merge:", item["other_memory_id"])

        print("Title 1:", item["memory_1_title"])
        print("Title 2:", item["memory_2_title"])

    print("\nPreview completed.")
    print("No database changes were made.")


if __name__ == "__main__":
    preview_approved_merges()
