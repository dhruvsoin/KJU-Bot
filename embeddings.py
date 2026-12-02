import pandas as pd
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from pathlib import Path
import sys

# Resolve paths relative to this script to avoid OS path issues
base_dir = Path(__file__).resolve().parent

# Allow optional CLI argument for CSV path; else default to dataset/chunks.csv
if len(sys.argv) > 1:
    csv_path = Path(sys.argv[1]).expanduser().resolve()
else:
    csv_path = base_dir / "college_bot" / "dataset" / "chunks.csv"

print(f"ℹ️ Using CSV path: {csv_path}")
if not csv_path.exists():
    raise FileNotFoundError(f"CSV file not found at: {csv_path}")

# Load dataset
df = pd.read_csv(csv_path)

# Determine the text column
candidate_columns = ["chunk", "chunk_text", "text", "content"]
text_column = next((c for c in candidate_columns if c in df.columns), None)
if text_column is None:
    raise KeyError(
        f"None of the expected text columns {candidate_columns} found in CSV. Available columns: {list(df.columns)}"
    )

# Extract text column (chunked data)
texts = df[text_column].fillna("").astype(str).tolist()

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Generate embeddings
embeddings = model.encode(texts)

# Save embeddings with FAISS
dimension = embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(np.array(embeddings))

# Ensure the output directory exists (App.py and Basic_UI.py read the index from here)
vector_store_dir = base_dir / "college_bot" / "vector_store"
vector_store_dir.mkdir(parents=True, exist_ok=True)
output_path = vector_store_dir / "index.faiss"
faiss.write_index(index, str(output_path))

print(f"✅ Embeddings generated and saved for {len(texts)} chunks at {output_path}.")
