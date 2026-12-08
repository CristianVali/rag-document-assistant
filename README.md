# RAG Document Assistant

Asistent minimal RAG: pui documentele tale (`.txt`, `.md`, `.pdf`) în `docs/`, pui întrebări, iar răspunsul se bazează doar pe ele.

## Cum funcționează
1. Documentele sunt împărțite în fragmente de ~200 de cuvinte.
2. Căutare locală cu BM25 (gratis, fără tokeni): se aleg cele mai relevante 3 fragmente.
3. Un singur apel LLM (Groq, plan gratuit) primește doar acele fragmente și întrebarea.
4. Răspunsul include sursele folosite.

## Rulare
~~~bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
~~~

Creează un fișier `.env` cu:
~~~
LLM_API_KEY=cheia_ta_groq
LLM_MODEL=openai/gpt-oss-20b
LLM_BASE_URL=https://api.groq.com/openai/v1
~~~

Apoi rulează `python rag.py`. Cheie gratuită: https://console.groq.com/keys

Documentele tale din `docs/` nu sunt urcate pe GitHub (vezi `.gitignore`).

## Idei de extindere
- Embeddings (căutare semantică) în locul BM25, sau căutare hibridă
- Tool-uri suplimentare, ca să devină agent
