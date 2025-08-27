from rag.tts import save_tts
from rag.rag_core import BookRAG
from rich import print

def main():
    print("RAG Librarian (CLI)  — scrie 'exit' ca să închizi.")
    rag = BookRAG(k=5)
    while True:
        q = input("\nTu: ").strip()
        if q.lower() in {"exit", "quit"}:
            break
        ans = rag.chat(q)
        print(f"\nAsistent: {ans}")

        try:
            audio_path = save_tts(ans, out_path="rag/output/recommendation.mp3", voice="alloy", response_format="mp3", streaming=True)
            print(f"[TTS] Audio salvat la: {audio_path}")
        except Exception as e:
            print(f"[TTS] Nu am putut genera audio: {e}")

if __name__ == "__main__":
    main()