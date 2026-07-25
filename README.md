# RAG Local - FastAPI + ChromaDB + Ollama

Một hệ thống **Retrieval-Augmented Generation (RAG)** chạy hoàn toàn local sử dụng:

- FastAPI
- ChromaDB
- Sentence Transformer Embedding
- Ollama (Qwen3)
- Chroma Vector Database

---

# 1. Kiến trúc hệ thống

```
                         ┌───────────────────────┐
                         │      User Upload      │
                         │ (PDF, DOCX, TXT...)   │
                         └────────────┬──────────┘
                                      │
                                      ▼
                              Parser / OCR
                                      │
                                      ▼
                           Text Extraction
                                      │
                                      ▼
                           Clean / Normalize
                                      │
                                      ▼
                                 Chunking
                                      │
                                      ▼
                         Embedding Model
                    (SentenceTransformer)
                                      │
                                      ▼
                              Vector Embedding
                                      │
                                      ▼
                                 ChromaDB
                          (HNSW Approximate ANN)
──────────────────────────────────────────────────────────────────────────────

                          User Question
                                │
                                ▼
                       Embedding Model
                                │
                                ▼
                         Query Embedding
                                │
                                ▼
                         ChromaDB Search
                        (Cosine Similarity)
                                │
                                ▼
                              Top K
                                │
                                ▼
                      Threshold Filtering
                                │
                                ▼
                        Prompt Builder
                                │
                                ▼
                         Ollama (Qwen3)
                                │
                                ▼
                             Response
```

---

# 2. Project Structure

```
rag-local
│
├── app
│   │
│   ├── services
│   │     ├── retriever.py
│   │     ├── rag.py
│   │     ├── prompt_builder.py
│   │     └── llm.py
│   │
│   ├── parser.py
│   ├── cleaner.py
│   ├── chunker.py
│   ├── embedding.py
│   ├── vector_db.py
│   ├── ingest.py
│   ├── chat.py
│   └── main.py
│
├── documents
│
├── chroma_db
│
├── env
│
├── requirements.txt
│
└── README.md
```

---

# 3. Kiến trúc

Project được chia thành 2 pipeline chính.

## 3.1 Indexing Pipeline

Được chạy khi import tài liệu.

```
Document

↓

Parser

↓

Cleaner

↓

Chunker

↓

Embedding

↓

VectorDB
```

Mục tiêu:

Chuyển document thành vector và lưu vào ChromaDB.

---

## 3.2 Retrieval Pipeline

Được chạy khi user hỏi.

```
Question

↓

Embedding

↓

VectorDB Search

↓

Top K

↓

Threshold

↓

Prompt Builder

↓

LLM

↓

Answer
```

---

# 4. Giải thích từng module

---

## parser.py

Chức năng:

- Đọc PDF
- Trích xuất text

Input

```
PDF
```

Output

```
Raw Text
```

---

## cleaner.py

Chức năng

- remove khoảng trắng
- remove ký tự thừa
- normalize text

Ví dụ

```
Hello...

World


```

↓

```
Hello World
```

---

## chunker.py

Chức năng

Chia document thành nhiều đoạn nhỏ.

Ví dụ

```
100 trang
```

↓

```
Chunk 1

Chunk 2

Chunk 3
```

Chunk được tạo theo

- chunk_size
- overlap

---

## embedding.py

Chức năng

Convert text

↓

Vector

Ví dụ

```
"Nhân viên nghỉ phép"
```

↓

```
[0.12,
0.45,
...
768 dimensions]
```

Model sử dụng

SentenceTransformer

---

## vector_db.py

Quản lý ChromaDB

Bao gồm

- add()
- search()
- count()

VectorDB sử dụng

```
HNSW
```

để tìm Approximate Nearest Neighbor.

Similarity sử dụng

```
Cosine Similarity
```

---

## retriever.py

Thực hiện Retrieval.

Pipeline

```
Question

↓

Embedding

↓

VectorDB Search

↓

Top K

↓

Threshold

↓

Return Context
```

Retriever KHÔNG gọi LLM.

---

## prompt_builder.py

Ghép

```
Context

+

Question
```

↓

Prompt

Ví dụ

```
Context

...

Question

...

Answer:
```

---

## llm.py

Gọi Local Model Server.

Hiện tại sử dụng

```
Ollama
```

REST API

```
http://localhost:11434
```

Model

```
qwen3:4b
```

---

## rag.py

Đây là Core Service.

Nó điều phối toàn bộ hệ thống.

Pipeline

```
Retriever

↓

Prompt Builder

↓

LLM
```

---

## ingest.py

Index toàn bộ document.

Pipeline

```
PDF

↓

Parser

↓

Cleaner

↓

Chunk

↓

Embedding

↓

VectorDB
```

---

## main.py

FastAPI Entry Point.

Expose API

```
/index

/search

/ask
```

---

# 5. Retrieval Architecture

```
Question
      │
      ▼
Embedding
      │
      ▼
VectorDB
      │
      ▼
Top K
      │
      ▼
Threshold
      │
      ▼
Prompt Builder
      │
      ▼
LLM
```

---

# 6. Vì sao cần Chunk?

LLM và Embedding đều có Context Window.

Không thể embedding cả document.

Chunk giúp

- giảm token
- tăng accuracy
- tăng tốc Retrieval

---

# 7. Vì sao cần Embedding?

LLM không search.

LLM chỉ sinh text.

Embedding giúp chuyển text thành vector để tìm kiếm bằng Cosine Similarity.

---

# 8. Vì sao dùng ChromaDB?

ChromaDB lưu

- Vector
- Metadata
- Document

và sử dụng

```
HNSW
```

để tăng tốc ANN Search.

---

# 9. HNSW

HNSW

=

Approximate Nearest Neighbor

Không tính khoảng cách tới toàn bộ vector.

Chỉ duyệt qua Neighbor.

Đánh đổi 1 phần độ chính xác nhưng nhanh hơn Brute Force rất nhiều.

---

# 10. Prompt Builder

Prompt Builder tạo Prompt cuối cùng.

Ví dụ

```
Context

...

Question

...

Answer
```

LLM chỉ nhìn thấy Prompt này.

---

# 11. Tech Stack

Backend

- FastAPI

Vector Database

- ChromaDB

Embedding

- Sentence Transformers

LLM

- Ollama
- Qwen3:4b

Language

- Python

---

# 12. Cài đặt

Clone project

```
git clone <repo>
```

Tạo Virtual Environment

Windows

```
python -m venv env
```

Activate

PowerShell

```
.\env\Scripts\Activate.ps1
```

CMD

```
env\Scripts\activate.bat
```

Install

```
pip install -r requirements.txt
```

---

# 13. Cài Ollama

Download

https://ollama.com

Pull model

```
ollama pull qwen3:4b
```

Run

```
ollama run qwen3:4b
```

Server

```
http://localhost:11434
```

---

# 14. Chạy Project

```
python -m uvicorn app.main:app --reload
```

Swagger

```
http://localhost:8000/docs
```

---

# 15. API

## Index Document

```
POST /index
```

Index tài liệu vào ChromaDB.

---

## Search

```
POST /search
```

Chỉ Retrieval.

Không gọi LLM.

---

## Ask

```
POST /ask
```

Pipeline

```
Question

↓

Retriever

↓

Prompt Builder

↓

LLM

↓

Answer
```

---

# 16. Libraries

```
fastapi

uvicorn

chromadb

sentence-transformers

pymupdf

requests

numpy

torch
```

---

# 17. Future Improvements

- Metadata Filtering
- MMR
- Re-ranking
- Hybrid Search (BM25 + Vector)
- Conversation Memory
- Streaming Response
- Multi-document Support
- Image Embedding (CLIP)
- OCR
- Docker
- PostgreSQL + pgvector
- Redis Cache
- Background Worker
- Async Processing

---

# 18. Learning Outcome

Sau project này đã hiểu được

- RAG Pipeline
- Indexing Pipeline
- Retrieval Pipeline
- Embedding
- Chunking
- Cosine Similarity
- HNSW
- Vector Database
- Prompt Engineering
- Local LLM
- FastAPI
- Ollama
- ChromaDB
