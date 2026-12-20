
import sys
from pathlib import Path

# ==========================================
# 1. PROJECT PATH
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))


# ==========================================
# 2. IMPORT LIBRARIES
# ==========================================

from fastmcp import FastMCP

from database.memory_db import (
    initialize_database,
    add_memory,
    search_memories,
    get_all_memories,
    get_memory_by_id,
    get_memories_by_date,
    get_memories_by_category,
    get_memories_by_type,
    get_memory_timeline,
    save_chat_message,
    get_chat_history,
    get_all_chat_history,
    clear_chat_history
)

from rag.retriever import (
    retrieve_context,
    conversational_retrieve
)

from memory.conversation_monitor import monitor_conversation


# ==========================================
# 3. CREATE MCP SERVER
# ==========================================

mcp = FastMCP("Digital Time Machine AI")


# ==========================================
# TOOL 1: CHECK SYSTEM
# ==========================================

@mcp.tool()
def check_system():
    """Check Digital Time Machine AI status."""

    return {
        "status": "active",
        "project": "Digital Time Machine AI",
        "database": "SQLite",
        "vector_database": "ChromaDB",
        "embedding_model": "all-MiniLM-L6-v2",
        "rag": "Enabled",
        "conversation_memory": "Enabled",
        "personal_memory": "Enabled",
        "time_travel_search": "Enabled",
        "personal_timeline": "Enabled"
    }


# ==========================================
# TOOL 2: SAVE PERSONAL MEMORY
# ==========================================

@mcp.tool()
def save_memory(
    title: str,
    content: str,
    category: str,
    memory_type: str = "fact",
    event_date: str = "",
    importance: int = 3,
    tags: list[str] | None = None,
    source: str = "manual"
):
    """
    Save a structured personal memory.

    memory_type examples:
    fact, achievement, goal, decision, experience,
    learning, project

    event_date format: YYYY-MM-DD
    importance: 1 to 5
    tags: list of keywords
    """

    if not title.strip() or not content.strip():
        return {
            "success": False,
            "error": "Title and content cannot be empty."
        }

    if not category.strip():
        return {
            "success": False,
            "error": "Category cannot be empty."
        }

    if not isinstance(importance, int) or not 1 <= importance <= 5:
        return {
            "success": False,
            "error": "Importance must be between 1 and 5."
        }

    try:
        memory_id = add_memory(
            title=title,
            content=content,
            category=category,
            memory_type=memory_type,
            event_date=event_date.strip() or None,
            importance=importance,
            tags=tags,
            source=source
        )

        return {
            "success": True,
            "memory_id": memory_id,
            "title": title,
            "category": category,
            "memory_type": memory_type,
            "event_date": event_date or None,
            "importance": importance,
            "tags": tags or [],
            "message": "Personal memory saved successfully."
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


# ==========================================
# TOOL 3: SEARCH PERSONAL MEMORIES
# ==========================================

@mcp.tool()
def find_memories(keyword: str):
    """Search saved personal memories by keyword."""

    if not keyword.strip():
        return {
            "error": "Please provide a keyword."
        }

    results = search_memories(keyword)

    return {
        "keyword": keyword,
        "total_results": len(results),
        "memories": results
    }


# ==========================================
# TOOL 4: LIST ALL MEMORIES
# ==========================================

@mcp.tool()
def list_all_memories():
    """Retrieve all saved personal memories."""

    results = get_all_memories()

    return {
        "total_memories": len(results),
        "memories": results
    }


# ==========================================
# TOOL 5: NORMAL RAG SEARCH
# ==========================================

@mcp.tool()
def search_knowledge_base(question: str):
    """Search technical documents using ChromaDB."""

    if not question.strip():
        return {
            "error": "Please enter a question."
        }

    try:
        result = retrieve_context(question, top_k=3)

        return {
            "question": result["question"],
            "total_results": result["total_results"],
            "retrieved_context": result["context"],
            "sources": result["sources"]
        }

    except Exception as error:
        return {
            "error": str(error)
        }


# ==========================================
# TOOL 6: SAVE CONVERSATION
# ==========================================

@mcp.tool()
def save_conversation(
    session_id: str,
    role: str,
    message: str
):
    """Save a user or assistant message in a session."""

    if not session_id.strip():
        return {
            "success": False,
            "error": "Session ID cannot be empty."
        }

    if role not in ["user", "assistant"]:
        return {
            "success": False,
            "error": "Role must be user or assistant."
        }

    if not message.strip():
        return {
            "success": False,
            "error": "Message cannot be empty."
        }

    message_id = save_chat_message(
        session_id,
        role,
        message
    )

    return {
        "success": True,
        "message_id": message_id,
        "session_id": session_id,
        "message": "Conversation saved successfully."
    }




# ==========================================
# TOOL: AUTOMATIC MEMORY MONITOR
# ==========================================

@mcp.tool()
def monitor_chat(
    session_id: str,
    user_message: str,
    assistant_message: str = ""
):
    """Save chat messages and automatically extract important memories."""

    try:
        memory_id = monitor_conversation(
            session_id,
            user_message,
            assistant_message or None
        )

        return {
            "success": True,
            "memory_id": memory_id,
            "message": "Conversation monitored successfully."
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


# ==========================================
# TOOL 7: GET CONVERSATION HISTORY
# ==========================================

@mcp.tool()
def get_conversation_history(
    session_id: str,
    limit: int = 10
):
    """Retrieve conversation history for one session."""

    if not session_id.strip():
        return {
            "error": "Session ID cannot be empty."
        }

    if limit < 1 or limit > 100:
        return {
            "error": "Limit must be between 1 and 100."
        }

    history = get_chat_history(session_id, limit)

    return {
        "session_id": session_id,
        "total_messages": len(history),
        "conversation": history
    }


# ==========================================
# TOOL 8: CONVERSATIONAL RAG SEARCH
# ==========================================

@mcp.tool()
def conversational_search(
    session_id: str,
    question: str,
    standalone_question: str = ""
):
    """
    Retrieve conversation history and search ChromaDB.

    standalone_question should be a rewritten question
    that makes sense without previous conversation.
    """

    if not session_id.strip():
        return {
            "error": "Session ID cannot be empty."
        }

    if not question.strip():
        return {
            "error": "Question cannot be empty."
        }

    try:
        history = get_chat_history(
            session_id,
            limit=10
        )

        conversation_context = "\n".join(
            [
                f"{item['role']}: {item['message']}"
                for item in history
            ]
        )

        search_question = (
            standalone_question.strip()
            if standalone_question.strip()
            else question.strip()
        )

        result = conversational_retrieve(
            question=search_question,
            conversation_context=conversation_context,
            top_k=3
        )

        return {
            "session_id": session_id,
            "original_question": question,
            "standalone_question": search_question,
            "history_messages": len(history),
            "retrieved_context": result["context"],
            "sources": result["sources"],
            "total_results": result["total_results"],
            "instruction": (
                "Use the conversation history and retrieved "
                "document context to answer the user. "
                "Prefer retrieved documents for factual "
                "claims. Mention the source filename."
            )
        }

    except Exception as error:
        return {
            "error": f"Conversational search failed: {str(error)}"
        }


# ==========================================
# TOOL 9: LIST ALL CONVERSATIONS
# ==========================================

@mcp.tool()
def list_all_conversations():
    """Retrieve all stored conversation messages."""

    history = get_all_chat_history()

    return {
        "total_messages": len(history),
        "conversation_history": history
    }


# ==========================================
# TOOL 10: DELETE CONVERSATION
# ==========================================

@mcp.tool()
def delete_conversation(session_id: str):
    """Delete all messages from a particular session."""

    if not session_id.strip():
        return {
            "success": False,
            "error": "Session ID cannot be empty."
        }

    deleted_count = clear_chat_history(session_id)

    return {
        "success": True,
        "session_id": session_id,
        "deleted_messages": deleted_count
    }


# ==========================================
# TOOL 11: SEARCH MEMORIES BY DATE
# ==========================================

@mcp.tool()
def search_memories_by_date(
    start_date: str,
    end_date: str
):
    """
    Search personal memories between two dates.

    Date format: YYYY-MM-DD

    Example:
    start_date = 2026-12-01
    end_date = 2026-12-31
    """

    if not start_date.strip() or not end_date.strip():
        return {
            "error": "Both start_date and end_date are required."
        }

    try:
        from datetime import date

        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)

        if start > end:
            return {
                "error": "Start date cannot be after end date."
            }

        results = get_memories_by_date(
            start_date,
            end_date
        )

        return {
            "start_date": start_date,
            "end_date": end_date,
            "total_memories": len(results),
            "memories": results
        }

    except ValueError:
        return {
            "error": "Invalid date. Use YYYY-MM-DD format."
        }


# ==========================================
# TOOL 12: GET PERSONAL TIMELINE
# ==========================================

@mcp.tool()
def get_personal_timeline(
    start_date: str = "",
    end_date: str = "",
    limit: int = 100
):
    """
    Retrieve personal memories in chronological order.

    Dates are optional.
    Memories without event_date use created_at.
    """

    if limit < 1 or limit > 500:
        return {
            "error": "Limit must be between 1 and 500."
        }

    try:
        from datetime import date

        if start_date:
            date.fromisoformat(start_date)

        if end_date:
            date.fromisoformat(end_date)

        if start_date and end_date:
            if date.fromisoformat(start_date) > date.fromisoformat(end_date):
                return {
                    "error": "Start date cannot be after end date."
                }

        results = get_memory_timeline(
            start_date=start_date or None,
            end_date=end_date or None,
            limit=limit
        )

        return {
            "start_date": start_date or "All dates",
            "end_date": end_date or "All dates",
            "total_memories": len(results),
            "timeline": results
        }

    except ValueError:
        return {
            "error": "Invalid date. Use YYYY-MM-DD format."
        }


# ==========================================
# TOOL 13: SEARCH MEMORIES BY CATEGORY
# ==========================================

@mcp.tool()
def search_memories_by_category(category: str):
    """
    Search memories by category.

    Examples:
    Learning, Project, Career, Personal
    """

    if not category.strip():
        return {
            "error": "Please provide a category."
        }

    results = get_memories_by_category(category)

    return {
        "category": category,
        "total_results": len(results),
        "memories": results
    }


# ==========================================
# TOOL 14: SEARCH MEMORIES BY TYPE
# ==========================================

@mcp.tool()
def search_memories_by_type(memory_type: str):
    """
    Search memories by memory type.

    Examples:
    fact, achievement, goal, decision,
    experience, learning, project
    """

    if not memory_type.strip():
        return {
            "error": "Please provide a memory type."
        }

    results = get_memories_by_type(memory_type)

    return {
        "memory_type": memory_type,
        "total_results": len(results),
        "memories": results
    }


# ==========================================
# TOOL 15: GET MEMORY DETAILS
# ==========================================

@mcp.tool()
def get_memory_details(memory_id: int):
    """Retrieve one personal memory using its ID."""

    if memory_id < 1:
        return {
            "error": "Memory ID must be a positive number."
        }

    result = get_memory_by_id(memory_id)

    if result is None:
        return {
            "success": False,
            "error": f"No memory found with ID {memory_id}."
        }

    return {
        "success": True,
        "memory": result
    }


# ==========================================
# 16. INITIALIZE DATABASE
# ==========================================

initialize_database()


# ==========================================
# 17. START MCP SERVER
# ==========================================

if __name__ == "__main__":
    print("Starting Digital Time Machine AI...")
    mcp.run()
