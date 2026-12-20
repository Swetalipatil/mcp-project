
import sys
import json
from pathlib import Path
from collections import Counter

import streamlit as st
from dotenv import load_dotenv

# 1. PROJECT CONFIGURATION
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env")

# 2. DATABASE IMPORTS
from database.memory_db import (
    get_all_memories,
    get_memory_timeline
)

# 3. STREAMLIT CONFIGURATION
st.set_page_config(
    page_title="Digital Time Machine AI",
    page_icon="🕒",
    layout="wide"
)

st.title("🕒 Digital Time Machine AI")
st.markdown(
    "Your Personal Intelligent Memory Management System"
)
st.divider()

# 4. FILE PATHS
REPORT_FILE = (
    PROJECT_ROOT
    / "memory"
    / "duplicate_review_results.json"
)

# 5. HELPER FUNCTIONS
def load_review_decisions():

    if not REPORT_FILE.exists():
        return []

    try:
        with open(REPORT_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError) as error:
        st.error(f"Review report error: {error}")
        return []


def get_memory_date(memory):

    return (
        memory.get("event_date")
        or memory.get("created_at")
        or "Date not available"
    )

# 6. LOAD DATABASE
try:
    memories = get_all_memories() or []
except Exception as error:
    st.error(f"Database loading error: {error}")
    st.stop()

decisions = load_review_decisions()

# 7. SIDEBAR NAVIGATION
st.sidebar.title("🕒 Digital Time Machine")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "All Memories",
        "Search Memories",
        "Timeline",
        "Duplicate Review",
        "RAG Chat"
    ]
)

# 8. DASHBOARD WITH ANALYTICS
if page == "Dashboard":

    st.header("📊 Dashboard Analytics")

    total_memories = len(memories)

    categories = Counter(
        str(m.get("category") or "Unknown")
        for m in memories
    )

    total_reviewed = len(decisions)

    preserved = sum(
        1 for d in decisions
        if d.get("human_decision") == "preserve_both"
    )

    approved = sum(
        1 for d in decisions
        if d.get("human_decision") == "keep_one"
    )

    skipped = sum(
        1 for d in decisions
        if d.get("human_decision") == "skipped"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Memories", total_memories)
    col2.metric("Categories", len(categories))
    col3.metric("Reviewed Pairs", total_reviewed)
    col4.metric("Approved Merges", approved)

    st.divider()

    st.subheader("📚 Memories by Category")

    if categories:
        st.bar_chart(dict(categories))
    else:
        st.info("No category data available.")

    st.divider()

    st.subheader("Duplicate Review Statistics")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Reviewed", total_reviewed)
    col2.metric("Preserved Pairs", preserved)
    col3.metric("Skipped Pairs", skipped)

    st.divider()

    st.subheader("🕒 Recent Memories")

    recent_memories = sorted(
        memories,
        key=lambda m: m.get("created_at") or "",
        reverse=True
    )

    for memory in recent_memories[:5]:

        with st.expander(
            f"Memory #{memory['id']}: {memory['title']}"
        ):

            st.write("Content:", memory["content"])
            st.write("Category:", memory.get("category"))
            st.write("Date:", get_memory_date(memory))
            st.write("Importance:", memory.get("importance"))

# 9. ALL MEMORIES
elif page == "All Memories":

    st.header("📚 All Saved Memories")

    st.write("Total memories:", len(memories))

    if not memories:

        st.info("No memories found.")

    else:

        for memory in memories:

            with st.expander(
                f"Memory #{memory['id']}: {memory['title']}"
            ):

                st.write("**Content:**", memory["content"])
                st.write("**Category:**", memory.get("category"))
                st.write("**Memory Type:**", memory.get("memory_type"))
                st.write("**Event Date:**", memory.get("event_date"))
                st.write("**Created At:**", memory.get("created_at"))
                st.write("**Importance:**", memory.get("importance"))
                st.write("**Tags:**", memory.get("tags"))
                st.write("**Source:**", memory.get("source"))

# 10. SEARCH MEMORIES
elif page == "Search Memories":

    st.header("🔎 Advanced Memory Search")

    keyword = st.text_input(
        "Search memories",
        placeholder="Try LangGraph, MCP, RAG..."
    )

    category_options = sorted({
        str(m.get("category"))
        for m in memories
        if m.get("category")
    })

    selected_category = st.selectbox(
        "Filter by category",
        ["All"] + category_options
    )

    results = memories

    if keyword:

        results = [
            m for m in results
            if keyword.lower() in (
                str(m.get("title", ""))
                + " "
                + str(m.get("content", ""))
            ).lower()
        ]

    if selected_category != "All":

        results = [
            m for m in results
            if m.get("category") == selected_category
        ]

    st.success(f"Found {len(results)} memories")

    if not results:
        st.info("No matching memories found.")

    for memory in results:

        with st.expander(
            f"Memory #{memory['id']}: {memory['title']}"
        ):

            st.write("Content:", memory["content"])
            st.write("Category:", memory.get("category"))
            st.write("Date:", get_memory_date(memory))
            st.write("Importance:", memory.get("importance"))

# 11. MEMORY TIMELINE
elif page == "Timeline":

    st.header("📅 Personal Memory Timeline")

    try:

        timeline = get_memory_timeline(limit=100) or []

        if not timeline:

            st.info("No timeline memories found.")

        else:

            for memory in timeline:

                st.markdown(
                    f"**{get_memory_date(memory)}**"
                )

                st.subheader(memory["title"])
                st.write(memory["content"])

                st.caption(
                    f"Category: {memory.get('category')} | "
                    f"Importance: {memory.get('importance')}"
                )

                st.divider()

    except Exception as error:

        st.error(f"Timeline loading error: {error}")

# 12. DUPLICATE REVIEW
elif page == "Duplicate Review":

    st.header("🔎 Duplicate Memory Review")

    if not decisions:

        st.info("No duplicate review report found.")

    else:

        preserved = sum(
            1 for item in decisions
            if item.get("human_decision") == "preserve_both"
        )

        approved = sum(
            1 for item in decisions
            if item.get("human_decision") == "keep_one"
        )

        skipped = sum(
            1 for item in decisions
            if item.get("human_decision") == "skipped"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Reviewed", len(decisions))
        col2.metric("Preserved", preserved)
        col3.metric("Approved for Merge", approved)

        st.divider()

        for index, item in enumerate(decisions, start=1):

            title = (
                f"Pair {index}: "
                f"Memory #{item['memory_1_id']} and "
                f"#{item['memory_2_id']}"
            )

            with st.expander(title):

                st.write("**Memory 1:**", item["memory_1_title"])
                st.write("**Memory 2:**", item["memory_2_title"])
                st.write("**Similarity:**", f"{item['similarity']}%")
                st.write("**Classification:**", item["classification"])
                st.write("**LLM Recommendation:**", item["llm_recommendation"])
                st.write("**LLM Reason:**", item["llm_reason"])
                st.write("**Your Decision:**", item["human_decision"])
                st.write("**Review Status:**", item["status"])

# 13. RAG CHAT
elif page == "RAG Chat":

    st.header("🤖 Chat with Your Documents")

    st.markdown(
        "Ask questions about the PDF and TXT documents "
        "stored in your ChromaDB knowledge base."
    )

    st.info(
        "Your existing ChromaDB collection is reused. "
        "No new vector database is created."
    )

    # Import existing retriever

    try:

        from rag.retriever import retrieve_context

        from langchain_openai import ChatOpenAI

    except Exception as error:

        st.error(f"RAG loading error: {error}")
        st.stop()

    # Check collection size

    try:

        from rag.retriever import collection

        total_chunks = collection.count()

        st.metric("Available Document Chunks", total_chunks)

    except Exception as error:

        st.error(f"ChromaDB connection error: {error}")
        st.stop()

    if total_chunks == 0:

        st.warning(
            "Your ChromaDB is empty. Add PDF or TXT files "
            "to rag/documents and run the ingestion script first."
        )

    # Clear conversation

    if st.button("Clear Chat"):

        st.session_state.rag_messages = []
        st.rerun()

    # Initialize chat history

    if "rag_messages" not in st.session_state:

        st.session_state.rag_messages = []

    # Display previous messages

    for message in st.session_state.rag_messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message.get("sources"):

                with st.expander("View Sources"):

                    for source in message["sources"]:

                        st.write(
                            f"Document: {source['source']} | "
                            f"Chunk: {source['chunk_number']}"
                        )

    # Accept new question

    question = st.chat_input(
        "Ask something about your documents..."
    )

    if question:

        st.session_state.rag_messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            if total_chunks == 0:

                answer = (
                    "Your knowledge base is empty. "
                    "Please ingest a PDF or TXT document first."
                )

                st.warning(answer)

                sources = []

            else:

                try:

                    with st.spinner(
                        "Searching documents and generating answer..."
                    ):

                        # Retrieve relevant document chunks

                        retrieved = retrieve_context(
                            question,
                            top_k=3
                        )

                        context = retrieved["context"]
                        sources = retrieved["sources"]

                        if not context.strip():

                            answer = (
                                "I could not find relevant information "
                                "in your uploaded documents."
                            )

                        else:

                            # Generate answer using OpenAI

                            llm = ChatOpenAI(
                                model="gpt-4o-mini",
                                temperature=0
                            )

                            prompt = f"""
You are a helpful assistant for a personal knowledge base.

Answer the user's question using ONLY the supplied document context.

Rules:
1. Do not invent facts.
2. If the answer is not present in the context, say:
   "I could not find this information in your documents."
3. Give a clear and beginner-friendly answer.
4. Use examples when the context supports them.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

                            response = llm.invoke(prompt)

                            answer = response.content

                    st.markdown(answer)

                    if sources:

                        with st.expander("View Sources"):

                            for source in sources:

                                st.write(
                                    f"Document: {source['source']} | "
                                    f"Chunk: {source['chunk_number']}"
                                )

                    else:

                        st.caption("No document sources were retrieved.")

                except Exception as error:

                    answer = f"RAG error: {error}"
                    sources = []

                    st.error(answer)

        # Save assistant response

        st.session_state.rag_messages.append({
            "role": "assistant",
            "content": answer,
            "sources": sources
        })

# 14. FOOTER
st.divider()

st.caption(
    "Digital Time Machine AI | Intelligent Memory Management"
)
