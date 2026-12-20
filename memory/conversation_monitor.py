from database.memory_db import save_chat_message
from memory.memory_classifier import classify_and_save_memory


def monitor_conversation(session_id, user_message, assistant_message=None):

    # Save user's message
    save_chat_message(session_id, "user", user_message)

    # Save assistant's reply, if provided
    if assistant_message:
        save_chat_message(session_id, "assistant", assistant_message)

    # Combine conversation
    conversation = f"""
    User: {user_message}
    Assistant: {assistant_message or ""}
    """

    # Send conversation to AI memory classifier
    memory_id = classify_and_save_memory(conversation)

    return memory_id


if __name__ == "__main__":

    session_id = "learning_001"

    user_message = "Today I learned how to build an MCP server using Python."

    assistant_message = "Great! You successfully learned MCP server development."

    result = monitor_conversation(
        session_id,
        user_message,
        assistant_message
    )

    print("Monitoring completed.")
    print("Memory ID:", result)