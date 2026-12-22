import os
import re
from typing import Any, Dict, List

import openai


def extract_dates(text: str) -> List[str]:
    dates = re.findall(r"\b\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}\b", text)
    return dates[:10]


def extract_vendor(text: str) -> str:
    patterns = [
        r"Vendor\s*:\s*([^\n]+)",
        r"\(\s*\"Vendor\"\s*\)\s*and\s*([^\n]+)",
        r"between\s+([^\n]+)\s*\(\"Vendor\"\)"
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            value = match.group(1).strip()
            if value:
                return re.sub(r"\s+", " ", value)
    return "Not identified"


def extract_contract_owner(text: str) -> str:
    match = re.search(r"between\s+([^\n]+)\s*\(\s*\"Vendor\"\s*\)\s*and\s*([^\n]+)\s*\(\s*\"Client\"\s*\)", text, flags=re.IGNORECASE)
    if match:
        return re.sub(r"\s+", " ", match.group(2)).strip()
    return "Not identified"


def fallback_summary(text: str, top_chunks: List[str]) -> Dict[str, Any]:
    dates = extract_dates(text)
    summary = " ".join(top_chunks[:3])
    metrics = {
        "contract_owner": extract_contract_owner(text),
        "vendor": extract_vendor(text),
        "effective_date": dates[0] if dates else "Not found",
        "renewal_date": dates[1] if len(dates) > 1 else "Not found",
        "critical_clauses": [
            "Service levels and uptime obligations",
            "Support response and incident handling commitments",
            "Renewal and termination conditions",
            "Confidentiality and data protection requirements"
        ],
        "summary": summary[:1200],
    }
    return metrics


def generate_llm_summary(chunks: List[str], contract_text: str) -> Dict[str, Any]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return fallback_summary(contract_text, chunks)

    client = openai.OpenAI(api_key=api_key)
    joined = "\n\n".join(chunks)

    response = client.responses.create(
        model="gpt-4o-mini",
        input=[
            {
                "role": "system",
                "content": "You are a contract review assistant. Use only the provided contract text. Return valid JSON with keys: contract_owner, vendor, effective_date, renewal_date, critical_clauses, summary. If a fact is not found, return 'Not found'."
            },
            {
                "role": "user",
                "content": f"Contract text:\n{joined}"
            }
        ],
        temperature=0.2,
    )

    content = response.output_text.strip()
    try:
        return __import__("json").loads(content)
    except Exception:
        return fallback_summary(contract_text, chunks)
