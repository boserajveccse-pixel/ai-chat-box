from typing import List, Tuple

from langchain_ollama import OllamaLLM
from src.vector_store import get_vector_store

SYSTEM_PROMPT = """
You are SupportMind AI, a support ticket resolution assistant.
Use only the given knowledge base context to answer.
If the context is not enough, say what information is missing.
Give the answer in this structure:
1. Issue Summary
2. Possible Root Cause
3. Step-by-Step Resolution
4. What to Check in Logs/DB/API
5. Suggested Customer Reply
"""


def _format_sources(docs) -> List[str]:
    sources = []
    for doc in docs:
        source = doc.metadata.get("source", "Unknown source")
        page = doc.metadata.get("page")
        if page is not None:
            sources.append(f"{source} - page {page + 1}")
        else:
            sources.append(source)
    return sorted(set(sources))


def generate_resolution(
    question: str,
    app_mode: str = "Support Ticket Assistant",
    response_language: str = "English"
) -> Tuple[str, List[str]]:

    vector_store = get_vector_store()
    retriever = vector_store.as_retriever(search_kwargs={"k": 4})
    docs = retriever.invoke(question)

    context = "\n\n".join(
        [
            f"Source: {doc.metadata.get('source', 'Unknown')}\n{doc.page_content}"
            for doc in docs
        ]
    )

    llm = OllamaLLM(
        model="qwen2.5:0.5b",
        base_url="http://localhost:11434"
    )

    if app_mode == "Support Ticket Assistant":
        instruction = """
You are a support ticket resolution assistant.
Give the answer in this format:
1. Issue Summary
2. Possible Root Cause
3. Step-by-step Resolution
4. Escalation Team
5. Suggested Customer Reply
"""

    elif app_mode == "Resume Shortlisting Assistant":
        instruction = """
You are a resume shortlisting assistant.
Compare the resumes with the job description.
Give the answer in this format:
1. Candidate Name
2. Matched Skills
3. Missing Skills
4. Experience Match
5. Match Score out of 100
6. Status: Shortlisted / Not Shortlisted
7. Reason
"""

    else:
        instruction = """
You are a tour planning assistant.
Give the answer in this format:
1. Destination
2. Number of Days
3. Day-wise Itinerary
4. Places to Visit
5. Food Suggestions
6. Approximate Budget
7. Travel Tips
"""

    if response_language == "English":
        language_instruction = "Write the complete answer in clear and professional English."

    elif response_language == "Tanglish":
        language_instruction = (
            "Answer ONLY in Tanglish. "
            "Do not use full English. "
            "Do not use Tamil script. "
            "Use Tamil words written in English letters. "
            "Use words like: indha, unga, pogalam, paakalam, budget, family-ku, nala, aprm, morning-la, evening-la, saapadu, travel. "
            "Example: Indha 2 days Ooty trip-ku Day 1 morning-la Botanical Garden pogalam, aprm Rose Garden paakalam. "
            "Every heading and every point must be in Tanglish."
        )

    else:
      language_instruction = (
        "Answer ONLY in Tamil script. "
        "Do not use English. "
        "Do not use Tanglish. "
        "Use simple Tamil words. "
        "Example: முதல் நாள் காலை Botanical Garden செல்லலாம்."
    )
    print("Selected Language:", response_language)
    prompt = f"""
Selected Assistant Mode: {app_mode}
Selected Response Language: {response_language}

Main Task:
{instruction}

Language Rule:
{language_instruction}

Knowledge Base Context:
{context}

User Question:
{question}

Very Important:
If Selected Response Language is English, answer ONLY in English.
If Selected Response Language is Tanglish, answer ONLY in Tanglish using English letters.
If Selected Response Language is Tamil, answer ONLY in Tamil script.
Do not copy English sentences directly from the knowledge base.
Convert the final answer into the selected response language.

Final Answer:
"""
    response = llm.invoke(prompt)
    return response, _format_sources(docs)