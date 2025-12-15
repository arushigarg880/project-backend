from typing import List, Tuple
import os
import json
import numpy as np

# Check FAISS availability
USE_FAISS = False
try:
    import faiss
    USE_FAISS = True
except Exception:
    USE_FAISS = False

from .feedback_agent import FeedbackAgent  # RL weight adjustments

MODELS_DIR = os.path.join(os.path.dirname(__file__), "..", "models")
FAISS_INDEX_PATH = os.path.join(MODELS_DIR, "faiss_index.faiss")
EMB_MAP_PATH = os.path.join(MODELS_DIR, "embedding_map.json")


class RetrievalAgent:
    def __init__(self):
        self.use_faiss = False
        self.index = None
        self.names = None
        self.vectors = None

        # CASE 1 — FAISS index exists
        if USE_FAISS and os.path.exists(FAISS_INDEX_PATH) and os.path.exists(EMB_MAP_PATH):
            try:
                self.index = faiss.read_index(FAISS_INDEX_PATH)
                with open(EMB_MAP_PATH, "r", encoding="utf-8") as f:
                    self.names = json.load(f)
                self.use_faiss = True
                return
            except Exception:
                self.use_faiss = False

        # CASE 2 — vectors.npy exists
        vectors_path = os.path.join(MODELS_DIR, "vectors.npy")
        names_path = os.path.join(MODELS_DIR, "names.json")
        if os.path.exists(vectors_path) and os.path.exists(names_path):
            self.vectors = np.load(vectors_path)
            with open(names_path, "r", encoding="utf-8") as f:
                self.names = json.load(f)
            return

        # CASE 3 — fallback dummy DB
        self._create_dummy_db()

    def _create_dummy_db(self):
        rng = np.random.RandomState(42)
        self.names = [
            "metformin",
            "atorvastatin",
            "lisinopril",
            "sertraline",
            "ibuprofen",
            "hydroxychloroquine"
        ]
        self.vectors = rng.rand(len(self.names), 128).astype("float32")

    def _embed_query(self, text: str) -> np.ndarray:
        # Deterministic embedding from hash
        seed = abs(hash(text)) % (2**32)
        rng = np.random.RandomState(seed)
        return rng.rand(1, 128).astype("float32")

    def retrieve(self, query: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """
        Retrieves top_k drug candidates for a disease using FAISS or fallback vectors.
        Then applies reinforcement learning adjustment from FeedbackAgent.
        """

        # Step 1 — Encode query vector
        qv = self._embed_query(query)

        # Step 2 — FAISS MODE
        if self.use_faiss:
            D, I = self.index.search(qv, top_k)
            results = []
            for idx, dist in zip(I[0], D[0]):
                if idx < 0:
                    continue
                # Convert FAISS distance → similarity score
                score = -float(dist)
                results.append((self.names[idx], score))
        else:
            # Step 2 — Fallback cosine similarity
            a = qv / (np.linalg.norm(qv, axis=1, keepdims=True) + 1e-12)
            b = self.vectors / (np.linalg.norm(self.vectors, axis=1, keepdims=True) + 1e-12)
            sims = (b @ a.T).squeeze()
            idxs = np.argsort(-sims)[:top_k]
            results = [(self.names[i], float(sims[i])) for i in idxs]

        # Step 3 — Apply RL Adjustments
        weights = FeedbackAgent().get_weights()
        score_adj = weights["repurpose_score_adjustment"]

        adjusted_results = []
        for name, score in results:
            new_score = score + score_adj
            # clamp 0–1
            new_score = max(min(new_score, 1.0), 0.0)
            adjusted_results.append((name, new_score))

        # Step 4 — Return adjusted ranking
        # Sort descending again after RL adjustment
        adjusted_results.sort(key=lambda x: x[1], reverse=True)

        return adjusted_results
