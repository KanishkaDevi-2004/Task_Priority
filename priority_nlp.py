from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

model = SentenceTransformer("all-MiniLM-L6-v2")

REFERENCE_TASKS = [
    ("Fix urgent production bug", "High"),
    ("Submit report before deadline", "High"),
    ("Prepare weekly report", "Medium"),
    ("Update documentation", "Medium"),
    ("Read a novel", "Low"),
    ("Plan weekend trip", "Low")
]

texts = [t[0] for t in REFERENCE_TASKS]
labels = [t[1] for t in REFERENCE_TASKS]
embeddings = model.encode(texts)

def analyze_priority(task):
    vec = model.encode([task])
    scores = cosine_similarity(vec, embeddings)
    return labels[np.argmax(scores)]
