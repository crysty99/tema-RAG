import json, os
import chromadb
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
from dotenv import load_dotenv

load_dotenv()

DB_PATH = "chroma"
COLLECTION = "book_summaries"

def main():
    with open("../data/book_summaries.json", "r", encoding="utf-8") as f:
        books = json.load(f)

    # Persistență pe disc; rulează și în memorie, dar pentru proiect folosim persistent.
    client = chromadb.PersistentClient(path=DB_PATH)

    embed_fn = OpenAIEmbeddingFunction(
        api_key=os.environ["OPENAI_API_KEY"],
        model_name="text-embedding-3-small"  # ieftin & bun pentru căutare semantică
    )

    # Creează sau recuperează colecția; spațiul cosine e default potrivit pentru embeddings OpenAI
    col = client.get_or_create_collection(
        name=COLLECTION,
        embedding_function=embed_fn
    )

    ids, docs, metas = [], [], []
    for i, b in enumerate(books):
        ids.append(str(i))
        # Pentru căutare, combinăm titlu + rezumat scurt + teme (îmbunătățește recall).
        docs.append(f"Title: {b['title']}\nSummary: {b['short_summary']}\nThemes: {', '.join(b['themes'])}")
        # Convert the themes list into a string
        metas.append({"title": b["title"], "themes": ", ".join(b["themes"])})

    # idempotent simplu: dacă rulezi din nou, șterge colecția veche
    if col.count() > 0:
        client.delete_collection(COLLECTION)
        col = client.get_or_create_collection(name=COLLECTION, embedding_function=embed_fn)

    col.add(ids=ids, documents=docs, metadatas=metas)
    print(f"Ingestat {len(ids)} cărți în colecția '{COLLECTION}' la {DB_PATH}/")

if __name__ == "__main__":
    main()