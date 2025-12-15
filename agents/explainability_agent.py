from typing import List, Dict, Any

class ExplainabilityAgent:
    def explain(self, drugs: List[str], prediction: Dict[str, Any]):
        parts = [
            f"Analysed {len(drugs)} drug(s).",
            f"Base risk from number of drugs: {prediction['base']:.2f}.",
        ]
        if prediction["extra"] > 0:
            parts.append(f"Interacting pairs added: {prediction['extra']:.2f}.")
        if prediction["age_factor"] > 0:
            parts.append(f"Age factor added: {prediction['age_factor']:.2f}.")

        parts.append(f"Final risk score: {prediction['risk_score']:.2f} (0-1).")

        if prediction["interacting_pairs"]:
            parts.append("Detected interacting pairs:")
            for a, b, reason in prediction["interacting_pairs"]:
                parts.append(f" - {a} + {b}: {reason}")

        text = " ".join(parts)
        return text, {"raw_prediction": prediction}
