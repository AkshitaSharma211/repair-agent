from functools import lru_cache
from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

@lru_cache  # build the index once, then reuse it
def index():
    entries = []
    for name in ("faq.md", "prices.md"):
        text = (Path(__file__).parent / name).read_text(encoding="utf-8")
        entries += [part.strip() for part in text.split("\n\n") if part.strip()]

    embed = SentenceTransformerEmbeddingFunction(model_name="BAAI/bge-small-en-v1.5")
    collection = chromadb.Client().get_or_create_collection("help", embedding_function=embed)
    collection.upsert(ids=[str(i) for i in range(len(entries))], documents=entries)
    return collection

def search(question):
    return index().query(query_texts=[question], n_results=2)["documents"][0]