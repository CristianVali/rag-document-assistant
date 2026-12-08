# RAG Document Assistant

A minimal RAG (Retrieval-Augmented Generation) assistant. Put your documents (`.txt`, `.md`, `.pdf`) in `docs/`, ask questions, and get answers based only on them.

## How it works
1. Documents are split into chunks of ~200 words.
2. Local keyword search with BM25 (free, no tokens used) picks the 3 most relevant chunks.
3. A single LLM call (Groq, free plan) receives only those chunks plus your question.
4. The answer includes the source files used.

If nothing relevant is found, no LLM call is made.

## Usage
~~~bash
git clone https://github.com/CristianVali/rag-document-assistant.git
cd rag-document-assistant

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
~~~

Create a `.env` file in the project folder:
~~~
LLM_API_KEY=your_groq_api_key
LLM_MODEL=openai/gpt-oss-20b
LLM_BASE_URL=https://api.groq.com/openai/v1
~~~

Get a free API key (no credit card) at https://console.groq.com/keys. Model names change over time, so check the models available to your account if you get a "model not found" error.

Put your documents in `docs/`, then run:
~~~bash
python rag.py
~~~
Or ask a single question: `python rag.py "your question"`

## Notes
- Your documents in `docs/` and your `.env` file are listed in `.gitignore`, so they are never uploaded to GitHub.
- Relevant chunks are sent to the LLM provider on each question, so avoid confidential documents.
- Scanned PDFs (images without selectable text) are not supported.

## Ideas for extension
- Embeddings (semantic search) instead of BM25, or hybrid search
- Extra tools, to turn it into an agent
