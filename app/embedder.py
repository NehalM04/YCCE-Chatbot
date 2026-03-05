from sentence_transformers import SentenceTransformer
from loguru import logger

MODEL_NAME = "all-MiniLM-L6-v2"

class Embedder:
    def __init__(self):
        logger.info("Loading embedding model %s", MODEL_NAME)
        self.model = SentenceTransformer(MODEL_NAME)

    def embed(self, texts: list[str]) -> list[list[float]]:
        embeddings = self.model.encode(texts, show_progress_bar=False)
        return [emb.tolist() if hasattr(emb, "tolist") else list(emb) for emb in embeddings]

_default = None

def get_embedder() -> Embedder:
    global _default
    if _default is None:
        _default = Embedder()
    return _default