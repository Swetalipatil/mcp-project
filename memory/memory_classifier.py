
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

from database.memory_db import add_memory, search_memories

# Load API key
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("OPENAI_API_KEY not found!")

client = OpenAI(api_key=api_key)


# --------------------------------
# CLASSIFY MEMORY USING LLM
# --------------------------------

def classify_memory(conversation):

    prompt = f"""
Analyze this conversation and identify useful
personal information worth remembering.

Conversation:
{conversation}

Return JSON with these fields:
should_save, title, content, category,
memory_type, importance, tags, event_date.

Allowed categories:
Personal, Learning, Achievement, Project,
Goal, Preference, Event, Other.

Do not invent information.
Set should_save false if nothing useful exists.
Importance must be between 1 and 5.
event_date must be YYYY-MM-DD or null.
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "You are a personal memory classification assistant."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"},
        temperature=0
    )

    return json.loads(
        response.choices[0].message.content
    )


# --------------------------------
# SAVE MEMORY INTO SQLITE
# --------------------------------

def classify_and_save_memory(conversation):

    result = classify_memory(conversation)

    print("\nLLM CLASSIFICATION RESULT:")
    print(json.dumps(result, indent=4))

    if not result.get("should_save"):
        print("No important memory found.")
        return None

    required = ["title", "content", "category", "memory_type"]

    for field in required:
        if not result.get(field):
            raise ValueError(f"Missing field: {field}")

    importance = result.get("importance", 3)

    if not isinstance(importance, int) or not 1 <= importance <= 5:
        importance = 3

    content = result["content"].strip()

    existing = search_memories(content)

    for item in existing:
        if item["content"].strip().lower() == content.lower():
            print("\nMemory already exists!")
            return item["id"]

    memory_id = add_memory(
        title=result["title"],
        content=content,
        category=result["category"],
        memory_type=result["memory_type"],
        event_date=result.get("event_date"),
        importance=importance,
        tags=result.get("tags", []),
        source="automatic_llm"
    )

    print("\nMEMORY SAVED SUCCESSFULLY!")
    print("Memory ID:", memory_id)

    return memory_id


# --------------------------------
# TEST
# --------------------------------

if __name__ == "__main__":

    conversation = """
    I successfully completed my Digital Time Machine AI
    project using Python, SQLite, MCP and RAG.

    I learned how to build an MCP server and connect
    it with Claude Desktop.
    """

    classify_and_save_memory(conversation)
