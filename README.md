# ContractClause AI

A prototype for summarizing IT application maintenance contract clauses using document upload, OCR/text extraction, chunking, embedding, and retrieval.

## Quick start

1. Create a virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Start the backend:

   ```bash
   uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
   ```

3. Open the frontend in the browser:

   - http://localhost:8000/ if serving static files from the same folder
   - or open the generated UI file directly if needed

## Notes

- The backend supports PDF and DOCX upload.
- The chunking logic is paragraph-aware and merges short chunks.
- The retrieval layer embeds chunks in a local vector store for top-k matching.
- If `OPENAI_API_KEY` is set, the app uses OpenAI for final summarization; otherwise it falls back to a deterministic summary generator.
