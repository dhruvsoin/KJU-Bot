import re, json, uuid
import pandas as pd
from pathlib import Path

# -------- CONFIG -------- #
RAW_FILE = Path("raw_data.txt")          # your single scraped file
BASE = Path("college_bot")               # project folder
CLEAN = BASE / "cleaned_texts"
STRUCT = BASE / "structured"
DATASET = BASE / "dataset"
# ------------------------- #

for p in [CLEAN, STRUCT, DATASET]:
    p.mkdir(parents=True, exist_ok=True)

def strip_headers(text: str):
    lines = []
    for line in text.splitlines():
        if re.match(r"^\s*(URL:|Status:|Content Length:)\b", line): continue
        if re.match(r"^\s*[=\-]{6,}\s*$", line): continue
        lines.append(line.rstrip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()

def normalize_whitespace(text: str):
    text = text.replace("\u201c", '"').replace("\u201d", '"').replace("\u2019", "'")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    return text.strip()

def is_heading(line: str):
    s = line.strip()
    if not s: return False
    if len(s) <= 60 and s.isupper(): return True
    words = [w for w in re.split(r"\s+", s) if w]
    cap_ratio = sum(1 for w in words if w[0:1].isupper()) / max(len(words), 1)
    punct_ratio = sum(1 for ch in s if ch in ",;:()[]") / max(len(s), 1)
    if len(s) <= 80 and cap_ratio >= 0.6 and punct_ratio < 0.08 and not s.endswith("."):
        return True
    if re.search(r"\b(BCA|B\.Sc\.?|MCA|AICTE|ATAL|FDP|Cyber|Security|Data Science)\b", s):
        return True
    return False

def split_sections(clean_text: str):
    sections, current_title, current_lines = [], "Overview", []
    for raw_line in clean_text.splitlines():
        line = raw_line.strip()
        if not line:
            current_lines.append("")
            continue
        if is_heading(line):
            if current_lines:
                content = "\n".join(current_lines).strip()
                if content: sections.append({"title": current_title, "content": content})
            current_title, current_lines = line, []
        else:
            current_lines.append(line)
    if current_lines:
        content = "\n".join(current_lines).strip()
        if content: sections.append({"title": current_title, "content": content})
    return sections

def sentence_split(text: str):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text)
    if len(parts) <= 1: parts = text.split("\n\n")
    return [p.strip() for p in parts if p.strip()]

def chunk_text(text: str, target_chars=1000, overlap_chars=150):
    sents, chunks, buf = sentence_split(text), [], ""
    for sent in sents:
        if len(buf) + len(sent) + 1 > target_chars and buf:
            chunks.append(buf.strip())
            buf = buf[-overlap_chars:] + " " + sent if overlap_chars and len(buf) > overlap_chars else sent
        else:
            buf = (buf + " " + sent).strip() if buf else sent
    if buf: chunks.append(buf.strip())
    return chunks

def main():
    raw = RAW_FILE.read_text(encoding="utf-8", errors="ignore")
    cleaned = normalize_whitespace(strip_headers(raw))
    sections = split_sections(cleaned)

    # Save cleaned text
    (CLEAN / "raw_data_clean.txt").write_text(cleaned, encoding="utf-8")

    # Save structured JSON
    doc_id = str(uuid.uuid4())
    json_path = STRUCT / "raw_data.json"
    json_path.write_text(json.dumps({"doc_id": doc_id, "sections": sections}, indent=2, ensure_ascii=False), encoding="utf-8")

    # Build chunks for chatbot
    rows = []
    for s_idx, sec in enumerate(sections):
        chunks = chunk_text(sec["content"], target_chars=1000, overlap_chars=150)
        for c_idx, chunk in enumerate(chunks):
            rows.append({
                "doc_id": doc_id,
                "section": sec["title"],
                "section_index": s_idx,
                "chunk_index": c_idx,
                "chunk_text": chunk
            })
    df = pd.DataFrame(rows)
    df.to_csv(DATASET / "chunks.csv", index=False, encoding="utf-8")

    print(f"✅ Processed {len(sections)} sections into {len(df)} chunks.")
    print(f"📂 Cleaned text saved at: {CLEAN/'raw_data_clean.txt'}")
    print(f"📂 Structured JSON saved at: {json_path}")
    print(f"📂 Chunks CSV saved at: {DATASET/'chunks.csv'}")

if __name__ == "__main__":
    main()
