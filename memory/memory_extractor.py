
from database.memory_db import add_memory, search_memories


# -----------------------------------------
# 1. MEMORY KEYWORD CLASSIFICATION
# -----------------------------------------

MEMORY_RULES = {
    "Achievement": {
        "keywords": [
            "completed", "successfully completed",
            "achieved", "finished", "won"
        ],
        "importance": 5,
        "memory_type": "achievement"
    },

    "Learning": {
        "keywords": [
            "learned", "studied", "understood",
            "practiced", "learning"
        ],
        "importance": 4,
        "memory_type": "learning"
    },

    "Project": {
        "keywords": [
            "built", "created", "developed",
            "implemented", "project"
        ],
        "importance": 5,
        "memory_type": "project"
    },

    "Goal": {
        "keywords": [
            "my goal", "i want to",
            "planning to", "aim to"
        ],
        "importance": 4,
        "memory_type": "goal"
    },

    "Preference": {
        "keywords": [
            "i prefer", "i like",
            "i dislike", "i love"
        ],
        "importance": 3,
        "memory_type": "preference"
    }
}


# -----------------------------------------
# 2. EXTRACT MEMORY FROM TEXT
# -----------------------------------------

def extract_memory(text):

    if not text or len(text.strip()) < 10:
        return None

    text = text.strip()
    lower_text = text.lower()

    # Identify category
    for category, rule in MEMORY_RULES.items():

        for keyword in rule["keywords"]:

            if keyword in lower_text:

                return {
                    "title": text[:80],
                    "content": text,
                    "category": category,
                    "memory_type": rule["memory_type"],
                    "importance": rule["importance"],
                    "tags": [category.lower()],
                    "source": "automatic"
                }

    return None


# -----------------------------------------
# 3. SAVE EXTRACTED MEMORY
# -----------------------------------------

def save_extracted_memory(text):

    memory = extract_memory(text)

    if memory is None:
        print("No important memory identified.")
        return None

    # Avoid saving exact duplicate content
    existing = search_memories(memory["content"])

    for item in existing:
        if item["content"].strip().lower() == memory["content"].lower():
            print("Memory already exists!")
            return item["id"]

    memory_id = add_memory(**memory)

    print("\nMemory saved successfully!")
    print("Memory ID:", memory_id)
    print("Category:", memory["category"])
    print("Memory Type:", memory["memory_type"])
    print("Importance:", memory["importance"])

    return memory_id


# -----------------------------------------
# 4. TEST MEMORY EXTRACTOR
# -----------------------------------------

if __name__ == "__main__":

    conversation = (
        "I successfully completed my RAG project "
        "using LangChain and ChromaDB today."
    )

    save_extracted_memory(conversation)
