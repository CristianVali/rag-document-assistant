import os
import re
import sys
import unicodedata
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from pypdf import PdfReader
from rank_bm25 import BM25Plus

load_dotenv()  # citește cheia din .env

DOCS_DIR = Path("docs")
CHUNK_WORDS = 200      # mărimea unui fragment, în cuvinte
OVERLAP_WORDS = 40     # suprapunere între fragmente
TOP_K = 3              # câte fragmente trimitem la model
MAX_OUTPUT_TOKENS = 1000

MODEL = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")
BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")


def read_file(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return path.read_text(encoding="utf-8", errors="ignore")


def chunk_text(text: str):
    words = text.split()
    step = CHUNK_WORDS - OVERLAP_WORDS
    for start in range(0, max(len(words), 1), step):
        piece = words[start:start + CHUNK_WORDS]
        if piece:
            yield " ".join(piece)


def tokenize(text: str):
    # litere mici + fără diacritice, ca "ș" să se potrivească cu "s"
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.findall(r"\w+", text)


def load_index():
    chunks = []  # lista de (nume_fisier, text_fragment)
    for path in sorted(DOCS_DIR.glob("*")):
        if path.suffix.lower() in {".txt", ".md", ".pdf"}:
            for chunk in chunk_text(read_file(path)):
                chunks.append((path.name, chunk))
    if not chunks:
        sys.exit("Nu am găsit documente (.txt, .md, .pdf) în folderul docs/.")
    bm25 = BM25Plus([tokenize(text) for _, text in chunks])
    return chunks, bm25


def retrieve(question: str, chunks, bm25):
    scores = bm25.get_scores(tokenize(question))
    best = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)[:TOP_K]
    return [chunks[i] for i in best if scores[i] > 0]


SYSTEM_PROMPT = (
    "Ești un asistent care răspunde STRICT pe baza contextului furnizat. "
    "Dacă răspunsul nu se află în context, spune clar că nu ai găsit informația "
    "în documente. Răspunde concis, în limba în care e pusă întrebarea."
)


def ask(client: OpenAI, question: str, chunks, bm25) -> str:
    hits = retrieve(question, chunks, bm25)
    if not hits:
        return "Nu am găsit nimic relevant în documente."
    context = "\n\n".join(f"[{name}]\n{text}" for name, text in hits)
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        max_tokens=MAX_OUTPUT_TOKENS,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nÎntrebare: {question}"},
        ],
    )
    sources = ", ".join(sorted({name for name, _ in hits}))
    return f"{response.choices[0].message.content}\n\nSurse: {sources}"


def main():
    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        sys.exit("Lipsește LLM_API_KEY. Verifică fișierul .env.")
    client = OpenAI(base_url=BASE_URL, api_key=api_key)
    chunks, bm25 = load_index()
    print(f"Am indexat {len(chunks)} fragmente. Scrie 'exit' pentru a ieși.\n")

    if len(sys.argv) > 1:  # mod o singură întrebare: python rag.py "întrebarea"
        print(ask(client, " ".join(sys.argv[1:]), chunks, bm25))
        return
    while True:
        question = input("Întrebare> ").strip()
        if question.lower() in {"exit", "quit", ""}:
            break
        print("\n" + ask(client, question, chunks, bm25) + "\n")


if __name__ == "__main__":
    main()
