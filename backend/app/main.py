import os
import uuid
from pathlib import Path
from typing import Any, Dict, List

from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.services.chunker import paragraph_aware_chunk
from backend.app.services.contract_ai import generate_llm_summary
from backend.app.services.text_extractor import extract_text
from backend.app.services.vector_store import LocalVectorStore

BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

app = FastAPI(title="ContractClause AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

vector_store = LocalVectorStore()
contracts: Dict[str, Dict[str, Any]] = {}


@app.get("/api/health")
def health() -> Dict[str, Any]:
    return {"status": "ok", "message": "ContractClause AI backend is running"}


@app.post("/api/upload")
async def upload_contract(file: UploadFile = File(...)) -> Dict[str, Any]:
    if not file.filename:
        return JSONResponse(status_code=400, content={"detail": "No file selected"})

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in {".pdf", ".doc", ".docx"}:
        return JSONResponse(status_code=400, content={"detail": "Only PDF and DOCX files are supported"})

    contract_id = uuid.uuid4().hex
    storage_path = UPLOAD_DIR / f"{contract_id}_{file.filename}"

    with storage_path.open("wb") as f:
        content = await file.read()
        f.write(content)

    try:
        text = extract_text(str(storage_path))
    except Exception as exc:
        return JSONResponse(status_code=500, content={"detail": f"Failed to extract text: {str(exc)}"})

    chunks = paragraph_aware_chunk(text)
    for idx, chunk in enumerate(chunks):
        vector_store.add(chunk, {
            "contract_id": contract_id,
            "chunk_index": idx,
            "filename": file.filename,
        })

    query = "Summarize key clauses, dates, service levels, renewal terms, termination, confidentiality, obligations and risks."
    results = vector_store.search(query, top_k=5)
    top_chunks = [item["text"] for item in results]

    summary = generate_llm_summary(top_chunks, text)
    contract_info = {
        "contract_id": contract_id,
        "filename": file.filename,
        "chunks_count": len(chunks),
        "summary": summary,
        "top_chunks": top_chunks,
        "text_preview": text[:1500],
    }
    contracts[contract_id] = contract_info

    return {
        "contract_id": contract_id,
        "filename": file.filename,
        "chunks_count": len(chunks),
        "summary": summary,
    }


@app.get("/api/contracts/{contract_id}")
def get_contract(contract_id: str) -> Dict[str, Any]:
    contract = contracts.get(contract_id)
    if not contract:
        return JSONResponse(status_code=404, content={"detail": "Contract not found"})
    return contract
