from app.embedding import EmbeddingService
from app.vector_db import VectorDB


class RetrieverService:

    def __init__(self):
        self.embedding = EmbeddingService()
        self.db = VectorDB()

    def search(self, question, top_k=5):

        vector = self.embedding.embed([question])

        result = self.db.search(
            vector[0],
            top_k
        )

        docs = result["documents"][0]
        distances = result["distances"][0]

        filtered = []

        THRESHOLD = 0.6

        for i in range(len(docs)):

            if distances[i] <= THRESHOLD:

                filtered.append({
                    "document": docs[i],
                    "distance": distances[i]
                })

        return filtered