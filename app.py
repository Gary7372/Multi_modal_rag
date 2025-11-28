import streamlit as st
from graph_builder import build_graph
from dotenv import load_dotenv
import os

load_dotenv()

st.set_page_config(
    page_title="Multi-Dimensional RAG (Groq)",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Multi-Dimensional RAG")
st.markdown(
    "Retrieves **Text**, **Tables**, and **Graphs**. Uses **Groq** to interpret tables; Graphs are pre-interpreted.")

with st.sidebar:
    st.header("Settings")
    if not os.getenv("GROQ_API_KEY"):
        st.error("⚠️ GROQ_API_KEY missing.")
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []


@st.cache_resource
def get_graph():
    return build_graph()


app_graph = get_graph()


# --- Helper to determine icon ---
def get_doc_icon(doc):
    # Check for specific types in metadata
    doc_type = doc.metadata.get("type", "text")

    if doc.metadata.get("table_processed", False):
        return "🔢 Table (Live Interpreted)"
    elif doc_type == "graph":
        return "📈 Graph (Pre-Interpreted)"
    elif doc_type == "table":
        # Fallback if table wasn't processed for some reason
        return "🔢 Table (Raw)"
    else:
        return "📄 Text"


# --- Display History ---
for msg_idx, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if "documents" in message:
            with st.expander("📚 View Retrieved Sources"):
                for doc_idx, doc in enumerate(message["documents"]):
                    icon_label = get_doc_icon(doc)
                    st.markdown(
                        f"**Source {doc_idx + 1}:** {doc.metadata.get('source', 'Unknown')} | **Page:** {doc.metadata.get('page', '?')}")
                    st.caption(f"Type: {icon_label}")
                    st.text_area(
                        label="Content",
                        value=doc.page_content,
                        height=150,
                        key=f"history_{msg_idx}_{doc_idx}",
                        disabled=True
                    )
                    st.divider()

# --- Chat Input ---
if query := st.chat_input("Ask about data trends, tables, or text..."):
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        status_placeholder = st.status("Thinking...", expanded=True)

        try:
            # Step 1: Retrieve
            status_placeholder.write("🔍 Retrieving documents...")
            result = app_graph.invoke({"query": query})

            documents = result["documents"]
            answer = result["answer"]

            # Count types for UI Feedback
            tables_interpreted = sum(1 for d in documents if d.metadata.get("table_processed"))
            graphs_found = sum(1 for d in documents if d.metadata.get("type") == "graph")

            # Step 2: Status Updates
            if tables_interpreted > 0:
                status_placeholder.write(f"🧮 Interpreting {tables_interpreted} tables with LLM...")

            if graphs_found > 0:
                status_placeholder.write(f"📈 Found {graphs_found} pre-analyzed graphs...")

            status_placeholder.write("✍️ Generating final answer...")

            # Step 3: Display
            message_placeholder.markdown(answer)
            status_placeholder.update(label="Complete", state="complete", expanded=False)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "documents": documents
            })

            # Step 4: Show Sources
            with st.expander("📚 View Retrieved Sources"):
                for i, doc in enumerate(documents):
                    icon_label = get_doc_icon(doc)
                    st.markdown(
                        f"**Source {i + 1}:** {doc.metadata.get('source', 'Unknown')} | **Page:** {doc.metadata.get('page', '?')}")
                    st.caption(f"Type: {icon_label}")
                    st.code(doc.page_content, language="markdown")
                    st.divider()

        except Exception as e:
            status_placeholder.update(label="Error", state="error")
            st.error(f"An error occurred: {str(e)}")