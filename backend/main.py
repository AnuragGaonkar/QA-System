import os
import re
import fitz  # PyMuPDF
from fastapi import FastAPI, UploadFile, File, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import ollama


global_chunks = []  # store PDF chunks
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")  
dim = 384
index = faiss.IndexFlatL2(dim)  

LLM_MODEL = "smollm2:1.7b"


app = FastAPI()

origins = ["http://localhost:3000", "http://127.0.0.1:3000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def extract_text_from_pdf(pdf_path):
    try:
        doc = fitz.open(pdf_path)
        text_chunks = []
        for page_num, page in enumerate(doc):
            text = page.get_text()
            sentences = re.split(r'(?<=[.?!])\s+', text)
            for sent in sentences:
                if len(sent.strip()) > 50:
                    text_chunks.append({
                        "text": sent.strip(),
                        "metadata": {"doc": os.path.basename(pdf_path), "page": page_num + 1}
                    })
        return text_chunks
    except Exception as e:
        print(f"Failed to read {pdf_path}: {e}")
        return []


def add_chunks_to_index(chunks):
    for chunk in chunks:
        embedding = embedding_model.encode(chunk["text"]).astype(np.float32)
        index.add(np.array([embedding]))
        global_chunks.append(chunk)


def retrieve_top_k(query, top_k=5):
    if not global_chunks:
        return []
    query_vec = embedding_model.encode(query).astype(np.float32)
    distances, indices = index.search(np.array([query_vec]), top_k)
    retrieved = [global_chunks[i] for i in indices[0]]
    return retrieved


def synthesize_answer_llm(question, passages):
    context = "\n".join([f"{p['metadata']['doc']} (p{p['metadata']['page']}): {p['text']}" for p in passages])
    prompt = f"""
You are a policy research assistant.
Read the following extracted context from multiple PDF documents:

{context}

Question: {question}

Please provide a detailed, coherent, human-readable answer in 70-150 words, synthesizing information from the context. Cite relevant documents and pages when appropriate.
"""
    try:
        response = ollama.chat(
            model=LLM_MODEL,
            messages=[{"role": "user", "content": prompt}]
        )
        print("Ollama chat response:", response)
        
        # Correct extraction
        if hasattr(response, "message") and response.message is not None:
            return response.message.content
        else:
            return "No answer generated."

    except Exception as e:
        print("LLM call failed:", e)
        return "Failed to generate answer."


# API Endpoints
@app.post("/upload_docs")
async def upload_docs(files: list[UploadFile] = File(...)):
    if not files:
        return {"error": "No files uploaded."}
    if len(files) > 5:
        return {"error": "Maximum 5 PDFs allowed."}

    os.makedirs("uploads", exist_ok=True)
    all_chunks = []

    for f in files:
        try:
            file_path = os.path.join("uploads", f.filename)
            with open(file_path, "wb") as out_file:
                content = await f.read()
                out_file.write(content)
            chunks = extract_text_from_pdf(file_path)
            all_chunks.extend(chunks)
        except Exception as e:
            print(f"Error processing {f.filename}: {e}")
            return {"error": f"Failed to process {f.filename}: {e}"}

    if not all_chunks:
        return {"error": "No text could be extracted from PDFs."}

    add_chunks_to_index(all_chunks)
    return {"message": f"Successfully ingested {len(files)} PDFs."}

class QueryRequest(BaseModel):
    question: str

@app.post("/analyse_query")
async def analyse_query(request: Request):
    data = await request.json()
    user_query = data.get("question", "")
    if not user_query:
        print("No query provided.")
        return {"error": "No query provided."}

    passages = retrieve_top_k(user_query, top_k=5)
    if not passages:
        return {"Extracted_Information": "No relevant context found in uploaded PDFs."}

    answer = synthesize_answer_llm(user_query, passages)
    return {"Extracted_Information": answer}

@app.get("/")
def root():
    return {"message": "Backend running with SmolLM2 mini LLM!"}
