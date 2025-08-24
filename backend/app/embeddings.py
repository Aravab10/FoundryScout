from sentence_transformers import SentenceTransformer
from .config import settings

_model = None

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(settings.embeddings_model)
    return _model

def embed(text: str):
    model = get_model()
    vec = model.encode([text], normalize_embeddings=True)[0]
    # Cast to python list of floats to store in pgvector
    return [float(x) for x in vec]
