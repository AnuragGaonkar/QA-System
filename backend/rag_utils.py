import os
import io
import json
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import numpy as np
import faiss
import requests
from typing import List, Tuple

OLLAMA_BASE = "http://localhost:11434"

def extract_text_with_ocr(pdf_path: str) -> str:
    text = ""
    pdf = fitz.open(pdf_path)
    for page_num in range(len(pdf)):
        page = pdf[page_num]
        page_text = page.get_text()
        if page_text.strip():
            text += page_text + "\n"
        else:
            pix = page.get_pixmap()
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            ocr_text = pytesseract.image_to_string(img)
            text += ocr_text + "\n"
    pdf.close()
    return text.strip()

def chunk_text(text: str, chunk_size_words: int = 400, overlap_words: int = 80) -> List[str]:
    words = text.split()
    if not words:
        return []
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size_words
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start = end - overlap_words
    return chunks

def embed_texts_ollama(texts: List[str], model: str = "nomic-embed-text") -> List[List[float]]:
    embeddings = []
    url = f"{OLLAMA_BASE}/api/embeddings"
    for t in texts:
        payload = {"model": model, "prompt": t}
        r = requests.post(url, json=payload, timeout=60)
        r.raise_for_status()
        j = r.json()
        emb = None
        if "embeddings" in j:
            emb = j["embeddings"][0] if isinstance(j["embeddings"], list) else j["embeddings"]
        elif "embedding" in j:
            emb = j["embedding"]
        elif "data" in j and "embedding" in j["data"][0]:
            emb = j["data"][0]["embedding"]
        if emb is None:
            raise ValueError(f"Unexpected embedding response: {j}")
        embeddings.append(emb)
    return embeddings

def build_faiss_index(chunks: List[str], embedding_model: str = "nomic-embed-text", index_path: str = None) -> Tuple[faiss.IndexFlatL2, List[str]]:
    if not chunks:
        raise ValueError("No chunks to index")
    embs = np.array(embed_texts_ollama(chunks, model=embedding_model)).astype('float32')
    dim = embs.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embs)
    if index_path:
        save_faiss_index(index, chunks, index_path)
    return index, chunks

def save_faiss_index(index: faiss.IndexFlatL2, chunks: List[str], index_path: str):
    faiss.write_index(index, index_path)
    meta_path = index_path + ".meta.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump({"chunks": chunks}, f, ensure_ascii=False, indent=2)

def load_faiss_index(index_path: str) -> Tuple[faiss.IndexFlatL2, List[str]]:
    index = faiss.read_index(index_path)
    meta_path = index_path + ".meta.json"
    with open(meta_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    chunks = data.get("chunks", [])
    return index, chunks

def retrieve_top_k(
    query: str,
    index: faiss.IndexFlatL2,
    chunks: List[str],
    k: int = 3,
    embedding_model: str = "nomic-embed-text"
) -> List[str]:
    # Get embedding vector for the query text
    q_emb = embed_texts_ollama([query], model=embedding_model)[0]
    
    # Convert embedding to numpy array with correct shape for FAISS search
    q_arr = np.array(q_emb, dtype='float32').reshape(1, -1)
    
    # Perform search for top k nearest neighbors
    distances, indices = index.search(q_arr, k)
    
    # Extract the chunks corresponding to the indices found
    results = [chunks[i] for i in indices[0] if 0 <= i < len(chunks)]
    
    return results

