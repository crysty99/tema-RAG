# Smart Librarian – AI with RAG + Tool

This project is an AI-powered chatbot that provides book recommendations based on user interests using Retrieval Augmented Generation (RAG) with ChromaDB and OpenAI GPT. The chatbot supplements recommendations with a detailed book summary through an integrated tool. Additionally, text-to-speech is generated for the output and both input and output undergo validation through moderation systems.

## Setup and Installation

1. Clone the repository and navigate to the project directory.
2. (Optional) Create and activate a virtual environment.
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Create a `.env` file in the project root with:
   ```
   OPENAI_API_KEY=your_openai_api_key
   ```

## Data Ingestion

Before starting the chatbot, run the ingestion script to vectorize the book data:
```
python rag/ingest.py
```
This indexes the book summaries from `data/book_summaries.json` into ChromaDB.

## Running the Chatbot

After ingestion is complete, run the chatbot using the CLI application:
```
python rag/main.py
```
The chatbot retrieves recommendations from the vector store, validates the input and output (using moderation tools), and utilizes GPT to generate recommendations along with detailed summaries. Additionally, the output is converted to speech for enhanced accessibility.

## Usage Examples

Try these queries:
- "I want a book about freedom and social control."
- "What do you recommend if I love fantastical stories?"
- "What is 1984 about?"

## Project Structure

- `README.md` – Documentation.
- `requirements.txt` – Python dependencies.
- `.env` – Environment variables (contains OPENAI_API_KEY).
- `data/book_summaries.json` – Book summary database.
- `rag/ingest.py` – Ingests and vectorizes book summaries into ChromaDB.
- `rag/client.py` – Initializes the OpenAI client.
- `rag/tools.py` – Contains the book summary retrieval tool.
- `rag/tts.py` – Text-to-speech functionality.
- `rag/moderation.py` – Input and output moderation utilities.
- `rag/rag_core.py` – Core logic for vector retrieval and chatbot interaction.
- `rag/main.py` – CLI entry point for running the chatbot.
