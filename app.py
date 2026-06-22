import os
import streamlit as st
from dotenv import load_dotenv

from src.document_loader import save_uploaded_file, load_documents_from_directory
from src.vector_store import process_and_store_documents, check_db_has_documents
from src.rag_chain import generate_resolution
from src.ticket_db import init_db, save_ticket, get_all_tickets

load_dotenv()
API_KEY_EXISTS = True

init_db()

st.markdown("""
<style>
/* App background */
.stApp {
    background: linear-gradient(135deg, #eef2ff 0%, #f8fafc 45%, #e0f2fe 100%);
    font-family: 'Segoe UI', sans-serif;
}

/* Main header */
.main-header {
    background: linear-gradient(135deg, #2563eb, #7c3aed);
    padding: 35px;
    border-radius: 22px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 10px 30px rgba(37, 99, 235, 0.25);
}

.main-header h1 {
    margin: 0;
    font-size: 42px;
    font-weight: 800;
    color: white !important;
}

.main-header p {
    margin-top: 12px;
    font-size: 18px;
    color: white !important;
}

/* Main card */
.feature-card {
    background: white;
    padding: 28px;
    border-radius: 18px;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
    border: 1px solid #e5e7eb;
    margin-bottom: 18px;
}

.feature-card h3 {
    color: #1e3a8a !important;
    margin-bottom: 12px;
}

.feature-card p {
    color: #111827 !important;
}

/* Sidebar background */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111827, #1e293b);
}

/* Sidebar headings */
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: white !important;
}

/* Sidebar normal markdown text */
section[data-testid="stSidebar"] .stMarkdown p {
    color: white !important;
}

/* Upload label text white */
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] label p {
    color: white !important;
}

/* File uploader box */
section[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.08);
    padding: 14px;
    border-radius: 14px;
}

/* File uploader inner white box text black */
section[data-testid="stSidebar"] [data-testid="stFileUploader"] section {
    background: white !important;
    border-radius: 10px !important;
}

section[data-testid="stSidebar"] [data-testid="stFileUploader"] section * {
    color: #111827 !important;
}

/* Upload button text black */
section[data-testid="stSidebar"] [data-testid="stFileUploader"] button {
    color: #111827 !important;
    background: #ffffff !important;
    border: 1px solid #d1d5db !important;
}

/* Process Documents button */
section[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    background: linear-gradient(135deg, #2563eb, #7c3aed) !important;
    color: white !important;
    border: none !important;
    padding: 12px 20px;
    border-radius: 14px;
    font-weight: 700;
}

/* Ticket history alert/info box */
section[data-testid="stSidebar"] div[data-testid="stAlert"] {
    background-color: #dbeafe !important;
    border-radius: 12px !important;
    color: #111827 !important;
}

section[data-testid="stSidebar"] div[data-testid="stAlert"] * {
    color: #111827 !important;
}

/* Expander ticket history */
section[data-testid="stSidebar"] details {
    background: white !important;
    border-radius: 12px !important;
}

section[data-testid="stSidebar"] details * {
    color: #111827 !important;
}

/* Main button */
.stButton > button {
    background: linear-gradient(135deg, #2563eb, #7c3aed);
    color: white;
    border: none;
    padding: 12px 20px;
    border-radius: 14px;
    font-weight: 700;
    box-shadow: 0 6px 16px rgba(37, 99, 235, 0.3);
}

/* Textarea */
textarea {
    border-radius: 14px !important;
    color: #111827 !important;
}
            /* Make sidebar processing/status text visible */
section[data-testid="stSidebar"] div,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {
    color: white !important;
}

/* But uploader inner box text should stay black */
section[data-testid="stSidebar"] [data-testid="stFileUploader"] section *,
section[data-testid="stSidebar"] [data-testid="stFileUploader"] button *,
section[data-testid="stSidebar"] [data-testid="stFileUploader"] small {
    color: #111827 !important;
}

/* Success / warning / info message visible */
section[data-testid="stSidebar"] div[data-testid="stAlert"],
section[data-testid="stSidebar"] div[data-testid="stAlert"] * {
    color: #111827 !important;
    opacity: 1 !important;
}

/* Spinner processing text visible */
section[data-testid="stSidebar"] div[data-testid="stSpinner"],
section[data-testid="stSidebar"] div[data-testid="stSpinner"] * {
    color: white !important;
    opacity: 1 !important;
}

/* Avoid disabled fade effect */
section[data-testid="stSidebar"] [disabled],
section[data-testid="stSidebar"] button:disabled {
    opacity: 1 !important;
            }
            /* Ticket History box text visible */
section[data-testid="stSidebar"] details,
section[data-testid="stSidebar"] details summary,
section[data-testid="stSidebar"] details p,
section[data-testid="stSidebar"] details span,
section[data-testid="stSidebar"] details div {
    background: white !important;
    color: #111827 !important;
    opacity: 1 !important;
}

/* Ticket expander title */
section[data-testid="stSidebar"] details summary *,
section[data-testid="stSidebar"] div[data-testid="stExpander"] *,
section[data-testid="stSidebar"] div[data-testid="stExpander"] p,
section[data-testid="stSidebar"] div[data-testid="stExpander"] span {
    color: #111827 !important;
    opacity: 1 !important;
}

/* Select dropdown text visible */
section[data-testid="stSidebar"] div[data-baseweb="select"] *,
section[data-testid="stSidebar"] div[data-baseweb="popover"] * {
    color: #111827 !important;
    opacity: 1 !important;
}

/* Textarea text and placeholder visible */
textarea,
textarea::placeholder {
    color: #111827 !important;
    opacity: 1 !important;
}
</style>
""", unsafe_allow_html=True)



with st.sidebar:
    st.header("Assistant Mode")

    app_mode = st.selectbox(
        "Select Mode",
        [
            "Support Ticket Assistant",
            "Resume Shortlisting Assistant",
            "Tour Suggestion Assistant"
        ]
    )
    response_language = st.selectbox(
    "Response Language",
    [
        "English",
        "Tanglish",
        "Tamil"
    ]
)

if app_mode == "Support Ticket Assistant":
    main_title = "🧠 SupportMind AI"
    main_subtitle = "AI assistant for customer support ticket resolution"
    upload_title = "Upload Support Knowledge Base"
    question_label = "Enter customer issue:"
    question_placeholder = "Example: Customer says payment deducted but order not created. What should support team do?"
    button_text = "🚀 Generate Resolution"

elif app_mode == "Resume Shortlisting Assistant":
    main_title = "📄 ResumeMind AI"
    main_subtitle = "AI assistant for resume screening and candidate shortlisting"
    upload_title = "Upload Resume Files"
    question_label = "Enter job description:"
    question_placeholder = "Example: We need a React developer with JavaScript, HTML, CSS, REST API and 1 year experience. Shortlist candidates."
    button_text = "🚀 Shortlist Candidates"

else:
    main_title = "🌍 TourMind AI"
    main_subtitle = "AI assistant for tour planning and travel suggestions"
    upload_title = "Upload Tour Knowledge Base"
    question_label = "Enter trip requirement:"
    question_placeholder = "Example: Suggest a 2 days Ooty trip plan under ₹5000 for friends."
    button_text = "🚀 Generate Tour Plan"

st.markdown(f"""
<div class="main-header">
    <h1>{main_title}</h1>
    <p>{main_subtitle}</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header(upload_title)

    uploaded_files = st.file_uploader(
        "Upload PDF or TXT files",
        type=["pdf", "txt"],
        accept_multiple_files=True
    )

    if uploaded_files:
        for file in uploaded_files:
            st.markdown(f"<p style='color:white;'>• {file.name}</p>", unsafe_allow_html=True)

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

st.markdown(f"""
<div class="feature-card">
    <h3>💬 Ask Your Question</h3>
    <p>{main_subtitle}. The AI will search uploaded documents and generate a proper answer.</p>
</div>
""", unsafe_allow_html=True)

user_question = st.text_area(
    question_label,
    placeholder=question_placeholder,
    height=140
)

if st.button(button_text):
    if not user_question.strip():
        st.warning("Please enter your question.")

    elif not check_db_has_documents():
        st.warning("⚠️ No documents found. Please upload and process documents first.")

    else:
        with st.spinner("Generating answer..."):
            try:
                answer, sources = generate_resolution(
                    user_question,
                    app_mode,
                    response_language
                )

                save_ticket(user_question, answer)

                st.header("AI Answer")
                st.markdown(answer)

                if sources:
                    st.header("Source References")
                    for source in sources:
                        st.markdown(f"- `{source}`")

            except Exception as e:
                st.error(f"Error generating answer: {e}")
    
            