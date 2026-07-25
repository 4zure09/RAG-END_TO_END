from fastapi import FastAPI
from fastapi import Body

from app.parser import PDFParser
from app.cleaner import TextCleaner
from app.chunker1 import TextChunker
from app.embedding import EmbeddingService
from app.vector_db import VectorDB
from app.services.retriever import RetrieverService

from app.services.prompt_builder import PromptBuilder

app = FastAPI()

parser = PDFParser()
cleaner = TextCleaner()

chunker = TextChunker(chunk_size=200, overlap=30)

embedding = EmbeddingService()

db = VectorDB()

builder = PromptBuilder()

retriever = RetrieverService()
from app.services.rag import RAGService

rag = RAGService()



@app.get("/clean")
def clean():

    text = parser.extract_text("documents/mau-noi-quy-lao-dong.pdf")

    clean_text = cleaner.clean(text)

    return {
        "text": clean_text
    }

@app.get("/chunk")
def chunk():

    text = parser.extract_text(
        "documents/mau-noi-quy-lao-dong.pdf"
    )

    text = cleaner.clean(text)

    chunks = chunker.split(text)

    return {
        "count": len(chunks),
        "chunks": chunks
    }

@app.get("/embed")
def embed():

    text = parser.extract_text(
        "documents/mau-noi-quy-lao-dong.pdf"
    )

    text = cleaner.clean(text)

    chunks = chunker.split(text)

    vectors = embedding.embed(chunks[:3])

    return {

        "dimension": len(vectors[0]),

        "chunks": len(chunks),

        "sample": vectors[0][:10].tolist()

    }

@app.get("/index")
def index():

    text = parser.extract_text(
        "documents/mau-noi-quy-lao-dong.pdf"
    )

    text = cleaner.clean(text)

    chunks = chunker.split(text)

    vectors = embedding.embed(chunks)

    ids = []

    metadatas = []

    for i in range(len(chunks)):

        ids.append(str(i))

        metadatas.append({
            "source": "noi_quy",
            "chunk": i
        })

    db.add(
        ids,
        chunks,
        vectors,
        metadatas
    )

    return {

        "chunks": len(chunks),

        "status": "success"

    }

@app.get("/count")
def count():

    return {

        "count": db.collection.count()

    }

#retrivel

@app.post("/search")
def search(question: str = Body(embed=True)):

    vector = embedding.embed([question])

    result = db.search(
        vector[0],
        top_k=5
    )

    docs = result["documents"][0]
    scores = result["distances"][0]

    return [
        {
            "score": scores[i],
            "document": docs[i]
        }
        for i in range(len(docs))
    ]

@app.post("/prompt")
def prompt(question: str = Body(embed=True)):

    vector = embedding.embed([question])

    result = db.search(
        vector[0],
        top_k=3
    )

    docs = result["documents"][0]

    prompt = builder.build(
        question,
        docs
    )

    return {

        "prompt": prompt

    }

@app.post("/search")
def search(question: str = Body(embed=True)):

    return retriever.search(question)



@app.post("/ask")
def ask(question: str = Body(embed=True)):

    answer = rag.ask(question)

    return {

        "answer": answer

    }