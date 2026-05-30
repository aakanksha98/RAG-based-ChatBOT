# Company Knowledge Chatbot

Minimal RAG chatbot built with FastAPI, OpenAI, ChromaDB, Pydantic, PyPDF, and a vanilla HTML/CSS/JavaScript frontend.

## Run Locally

1. Create and activate a Python 3.12+ virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and set `OPENAI_API_KEY`.
4. Start the app:

```bash
uvicorn app.main:app --reload
```

5. Open `http://127.0.0.1:8000`.

## Demo Flow

1. Click **Upload Document**.
2. Select a PDF, TXT, or CSV file.
3. Wait for the success message.
4. Ask a question.
5. Review the grounded answer and sources.
