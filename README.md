# ContractClause AI

**[Open the live demo](https://contractclause.vercel.app/)** · [Download the sample contract](https://raw.githubusercontent.com/pranavi-0906/contractclause/main/sample_contract.docx)

ContractClause AI is a prototype for reviewing IT maintenance agreements. It ranks passages about service levels, renewal terms and other obligations, then assembles an editable summary for a reviewer to check against the original document.

> **Use sample documents only.** The local API stores uploaded files on disk and shares one search index across uploads. A summary can include text from a previous contract.

## Try the sample

1. Download the sample DOCX above and open the live demo.
2. Click the box under **Upload Contract** to select the file. The hosted interface accepts text-based PDFs and DOCX files up to 4 MiB.
3. In **AI-generated narrative**, look for the **99.9%** availability target, **30-minute** critical incident response time and **60-day** notice period. Check the wording against the agreement.
4. Edit the narrative and choose **Export CSV** or **Export PDF**. The PDF option opens the browser’s print dialog.

The narrative and filename update after upload. The contract viewer, dashboard cards and export metadata display fixed examples. Verify names and dates in the original document.

## How the local version works

| Stage | Implementation |
| --- | --- |
| Extract | [PyMuPDF and python-docx](backend/app/services/text_extractor.py) read selectable PDF text and DOCX paragraphs. Scanned images need OCR before upload. |
| Chunk | The [chunker](backend/app/services/chunker.py) groups paragraphs, splits long passages at sentence boundaries and merges short fragments. |
| Retrieve | The [NumPy index](backend/app/services/vector_store.py) hashes words into 128-dimensional vectors and ranks passages by cosine similarity to a fixed contract review query. |
| Summarize | Without an API key, the [summarizer](backend/app/services/contract_ai.py) combines up to three top passages, caps the excerpt at 1,200 characters and uses patterns to identify parties and dates. |

## Run locally

Use Python 3.12. Start both terminals in the repository root. Leave `OPENAI_API_KEY` unset for the local extractive workflow.

**Terminal 1 — FastAPI backend**

```bash
python -m venv .venv
```

Activate the environment with `.\.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` on macOS and Linux. Then run the following commands.

```bash
python -m pip install -r requirements.txt
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8001
```

**Terminal 2 — Web interface**

```bash
python -m http.server 5500 --bind 127.0.0.1
```

Open [the local interface](http://127.0.0.1:5500/) or [the interactive API docs](http://localhost:8001/docs). The [frontend](script.js) sends requests to `http://localhost:8001`. The hosted demo uses its own `/api/upload` endpoint.

## Prototype limits

- Restart the local API between documents to clear the in-memory index. Files remain in the Git-ignored `uploads/` folder until you remove them.
- The sample agreement can return the client as the vendor. Date extraction uses the order dates appear in the text, so check each field before relying on it.
- The optional OpenAI integration calls the Responses API, which the pinned SDK version (`1.58.1`) does not support. The local workflow above works without an API key.
