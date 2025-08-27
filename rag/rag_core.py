import os
import json
from typing import List, Dict
from dotenv import load_dotenv
import chromadb
from client import get_client
from tools import get_summary_by_title
from moderation import check_user_input, check_model_output

load_dotenv()

DB_PATH = "chroma"
COLLECTION = "book_summaries"
MODEL = "gpt-4o-mini"

client = get_client()

def connect_collection():
    from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
    embed_fn = OpenAIEmbeddingFunction(
        api_key=os.environ["OPENAI_API_KEY"],
        model_name="text-embedding-3-small"
    )
    chroma = chromadb.PersistentClient(path=DB_PATH)
    return chroma.get_or_create_collection(name=COLLECTION, embedding_function=embed_fn)


class BookRAG:
    def __init__(self, k: int = 5):
        self.col = connect_collection()
        self.k = k

    def retrieve(self, query: str) -> List[Dict]:
        res = self.col.query(
            query_texts=[query],
            n_results=self.k,
            include=["documents", "metadatas", "distances"]
        )
        items = []
        for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
            items.append({
                "title": meta["title"],
                "themes": meta["themes"],
                "short": doc,
                "score": float(dist)
            })
        return items

    def _tool_spec(self):
        return [{
            "type": "function",
            "function": {
                "name": "get_summary_by_title",
                "description": "Returnează rezumatul complet pentru un titlu exact.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string", "description": "Titlul EXACT al cărții din candidații RAG."}
                    },
                    "required": ["title"]
                }
            }
        }]

    def chat(self, user_query: str) -> str:
        blocked, reason, _ = check_user_input(user_query)
        if blocked:
            return (
                "Prefer să nu continui cu acest mesaj. "
                f"Motiv: {reason}. Te rog reformulează politicos și fără elemente periculoase."
            )


        candidates = self.retrieve(user_query)
        context = "\n\n".join(
            f"[{i+1}] Title: {c['title']}\n{c['short']}"
            for i, c in enumerate(candidates)
        )

        messages = [
            {
                "role": "system",
                "content":
                ("Ești un asistent de recomandări de cărți. "
                 "Alege EXACT un titlu din lista 'Candidați RAG' care răspunde cel mai bine cererii. "
                 "Explică pe scurt de ce. Apoi cere tool-ul 'get_summary_by_title' cu titlul ales.")
            },
            {
                "role": "user",
                "content":
                (f"Întrebarea utilizatorului: {user_query}\n\n"
                 f"Candidați RAG (din vector store):\n{context}\n\n"
                 "Ieșire dorită: 'Recomand: <Titlu>' + justificare scurtă, apoi apelează tool-ul.")
            }
        ]

        # lăsăm modelul să decidă titlul și să ceară tool-ul
        first = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=self._tool_spec(),
            tool_choice="auto"
        )

        msg = first.choices[0].message

        if msg.tool_calls:
            for call in msg.tool_calls:
                if call.function.name == "get_summary_by_title":

                    args = json.loads(call.function.arguments or "{}")
                    title = args.get("title", "")
                    full = get_summary_by_title(title)
                    print(f"[DEBUG] Tool call for title: {title}")

                    messages.append(msg)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": call.id,
                        "name": "get_summary_by_title",
                        "content": full
                    })
                    # al doilea call ca modelul să compună răspunsul final pentru utilizator
                    final = client.chat.completions.create(
                        model=MODEL,
                        messages=messages
                    )
                    final_text = final.choices[0].message.content.strip()

                    out_blocked, out_reason, _ = check_model_output(final_text)
                    if out_blocked:
                        return (
                            "Nu pot livra varianta exactă deoarece conținea elemente sensibile "
                            f"({out_reason}). Putem reformula întrebarea sau îți pot oferi o variantă generală/sigură."
                        )
                    return final_text

        fallback_text = (msg.content or "").strip()
        if fallback_text:
            out_blocked, out_reason, _ = check_model_output(fallback_text)
            if out_blocked:
                return (
                    "Nu pot livra varianta exactă deoarece conținea elemente sensibile "
                    f"({out_reason}). Putem reformula întrebarea sau îți pot oferi o variantă generală/sigură."
                )
        return fallback_text