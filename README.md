# SupportMind AI

AI support ticket resolution chatbot using Streamlit + OpenAI + RAG + ChromaDB.

## How to run

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Open `.env` and add your OpenAI key:

```env
OPENAI_API_KEY=sk-your-key-here
```

Run:

```bash
streamlit run app.py
```

## How to test

1. Upload PDF/TXT knowledge base files from the sidebar.
2. Click **Process Documents**.
3. Enter a support issue.
4. Click **Generate Resolution**.

Example questions:

- Customer says payment deducted but order not created. What should I do?
- User unable to login after entering correct password. What are possible reasons?
- Tenant update API accepts invalid phone number. Give test cases and solution.
- API returns 500 error while updating tenant. What should support team check?
