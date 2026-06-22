import os
import streamlit as st
from dotenv import load_dotenv

from src.document_loader import save_uploaded_file, load_documents_from_directory
from src.vector_store import process_and_store_documents, check_db_has_documents
from src.rag_chain import generate_resolution
from src.ticket_db import init_db, save_ticket, get_all_tickets

load_dotenv()
API_KEY_EXISTS = bool(os.getenv("OPENAI_API_KEY"))

init_db()

st.set_page_config(page_title="SupportMind AI", page_icon="🧠", layout="wide")

st.title("🧠 SupportMind AI")
st.subheader("AI Support Ticket Resolution Assistant")

with st.sidebar:
    st.header("Upload Knowledge Base")

    uploaded_files = st.file_uploader(
        "Upload PDF or TXT files",
        type=["pdf", "txt"],
        accept_multiple_files=True,
    )

    if uploaded_files:
        st.write("Selected files:")
        for file in uploaded_files:
            st.write(f"- {file.name}")

    if st.button("Process Documents", type="primary"):
        if not uploaded_files:
            st.warning("Please upload files first.")
        else:
            with st.spinner("Processing documents..."):
                try:
                    for file in uploaded_files:
                        save_uploaded_file(file)

                    docs = load_documents_from_directory()
                    if docs:
                        num_chunks = process_and_store_documents(docs)
                        st.success(
                            f"Successfully processed {len(docs)} document pages/files into {num_chunks} chunks!"
                        )
                    else:
                        st.warning("No text could be extracted from the uploaded documents.")
                except Exception as e:
                    st.error(f"Error processing documents: {e}")

    st.divider()
    st.header("Ticket History")

    tickets = get_all_tickets()
    if tickets:
        for ticket in tickets:
            with st.expander(f"Ticket #{ticket['id']} ({ticket['created_at']})"):
                st.markdown("**Question:**")
                st.write(ticket["question"])
                st.markdown("**Resolution:**")
                st.markdown(ticket["answer"])
    else:
        st.info("No previous tickets found.")

st.header("Ask Support Issue")

if not API_KEY_EXISTS:
    st.error("⚠️ OPENAI_API_KEY is not set in the .env file.")

user_question = st.text_area(
    "Enter customer issue:",
    placeholder="Customer says payment deducted but order not created. What should I do?",
    height=120,
)

if st.button("Generate Resolution"):
    if not API_KEY_EXISTS:
        st.error("Cannot generate resolution without OPENAI_API_KEY.")
    elif not user_question.strip():
        st.warning("Please enter a customer issue.")
    elif not check_db_has_documents():
        st.warning("⚠️ No documents found. Upload and process knowledge base files first.")
    else:
        with st.spinner("Analyzing knowledge base and generating resolution..."):
            try:
                answer, sources = generate_resolution(user_question)
                save_ticket(user_question, answer)

                st.header("AI Resolution")
                st.markdown(answer)

                if sources:
                    st.header("Source References")
                    for source in sources:
                        st.markdown(f"- `{source}`")
            except Exception as e:
                st.error(f"Error generating resolution: {e}")
                st.info("Check your OpenAI API key, package installation, and internet connection.")
