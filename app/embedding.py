from sentence_transformers import SentenceTransformer


class EmbeddingService:

    def __init__(self):

        self.model = SentenceTransformer(
            "intfloat/multilingual-e5-small"
        )

    def embed(self, texts):

        return self.model.encode(
            texts,
            normalize_embeddings=True
        )