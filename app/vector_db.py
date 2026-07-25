import chromadb


class VectorDB:

    def __init__(self):

        self.client = chromadb.PersistentClient(
            path="./chroma_db"
        )

        self.collection = self.client.get_or_create_collection(
            name="company_docs"
        )

    def add(self, ids, documents, embeddings, metadatas):

        self.collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings.tolist(),
            metadatas=metadatas
        )

    def search(self, embedding, top_k=3):

        return self.collection.query(
            query_embeddings=[embedding.tolist()],
            n_results=top_k
        )