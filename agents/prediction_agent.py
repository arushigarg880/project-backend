from typing import List, Dict, Any

KNOWN_INTERACTIONS = {
    ("aspirin", "ibuprofen"): "Increased risk of GI bleeding (NSAID + NSAID).",
    ("warfarin", "ibuprofen"): "Warfarin + NSAID increases bleeding risk.",
    ("warfarin", "aspirin"): "Warfarin + aspirin increases bleeding risk.",
}

def _norm(s: str) -> str:
    return s.strip().lower()

class PolypharmacyPredictionAgent:
    def predict(self, drugs: List[str], age: int | None = None) -> Dict[str, Any]:
        drugs_norm = [_norm(d) for d in drugs]
        n = len(drugs_norm)
        base = min(0.05 * n, 0.5)

        interacting_pairs = []
        extra = 0.0

        for i in range(n):
            for j in range(i+1, n):
                a, b = drugs_norm[i], drugs_norm[j]
                key = (a, b) if (a, b) in KNOWN_INTERACTIONS else ((b, a) if (b, a) in KNOWN_INTERACTIONS else None)
                if key:
                    reason = KNOWN_INTERACTIONS[key]
                    interacting_pairs.append((drugs[i], drugs[j], reason))
                    extra += 0.25

        age_factor = 0.0
        if age and age >= 65:
            age_factor = 0.1

        risk_score = min(1.0, base + extra + age_factor)

        return {
            "risk_score": risk_score,
            "interacting_pairs": interacting_pairs,
            "base": base,
            "extra": extra,
            "age_factor": age_factor
        }
