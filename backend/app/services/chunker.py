import re
from typing import List


def estimate_tokens(text: str) -> int:
    return max(1, len(re.findall(r"\S+", text)))


def split_long_paragraph(paragraph: str, max_tokens: int = 450) -> List[str]:
    sentences = re.split(r"(?<=[.!?])\s+", paragraph.strip())
    if not sentences:
        return [paragraph.strip()]

    parts: List[str] = []
    current = ""

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        if not current:
            current = sentence
            continue

        if estimate_tokens(current) + estimate_tokens(sentence) <= max_tokens:
            current = f"{current} {sentence}"
        else:
            parts.append(current)
            current = sentence

    if current:
        parts.append(current)

    return [part.strip() for part in parts if part.strip()]


def paragraph_aware_chunk(text: str, target_tokens: int = 450, min_tokens: int = 180) -> List[str]:
    cleaned = re.sub(r"\r\n?", "\n", text)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    cleaned = re.sub(r"[ \t]+", " ", cleaned)

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", cleaned) if p.strip()]
    if not paragraphs:
        return []

    chunks: List[str] = []
    current = ""

    for paragraph in paragraphs:
        paragraph = paragraph.strip()
        para_tokens = estimate_tokens(paragraph)

        if para_tokens > target_tokens:
            if current:
                chunks.append(current.strip())
                current = ""
            for sub in split_long_paragraph(paragraph, target_tokens):
                sub_tokens = estimate_tokens(sub)
                if sub_tokens < min_tokens and chunks:
                    chunks[-1] = f"{chunks[-1]} {sub}".strip()
                else:
                    chunks.append(sub.strip())
            continue

        if not current:
            current = paragraph
            continue

        if estimate_tokens(current) + para_tokens <= target_tokens:
            current = f"{current} {paragraph}"
        else:
            chunks.append(current.strip())
            current = paragraph

    if current:
        chunks.append(current.strip())

    merged: List[str] = []
    for chunk in chunks:
        chunk_tokens = estimate_tokens(chunk)
        if not merged:
            merged.append(chunk)
            continue

        if chunk_tokens < min_tokens:
            merged[-1] = f"{merged[-1]} {chunk}".strip()
        else:
            merged.append(chunk)

    return [chunk.strip() for chunk in merged if chunk.strip()]
