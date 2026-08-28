from typing import List
from sentence_transformers import SentenceTransformer


class EmbeddingService:
    def generate_single_embedding(
        self, 
        model: SentenceTransformer, 
        text: str
    ) -> List[float]:
        """Generates a normalized embedding for a single string query."""
        embedding = model.encode(
            text,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )
        return embedding.tolist()

    def generate_embeddings(
        self,
        model: SentenceTransformer,
        texts: List[str],
        batch_size: int = 64,
    ) -> List[List[float]]:
        """Generates normalized embeddings for a batch of strings."""
        if not texts:
            return []

        embeddings = model.encode(
            texts,
            batch_size=batch_size,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return embeddings.tolist()


embedding_service = EmbeddingService()