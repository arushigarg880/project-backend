from .prediction_agent import PolypharmacyPredictionAgent
from .explainability_agent import ExplainabilityAgent
from .feedback_agent import FeedbackAgent
from database import save_history

class Orchestrator:
    def __init__(self):
        self.pred = PolypharmacyPredictionAgent()
        self.xai = ExplainabilityAgent()
        self.feedback = FeedbackAgent()

    def run_polypharmacy(self, drugs, age=None):
        """
        Full agent pipeline:
        1. Prediction
        2. RL weight adjustments (risk + interaction penalties)
        3. Explanation
        4. History saving
        """

        # Step 1: Base prediction
        prediction = self.pred.predict(drugs, age=age)

        # Step 2: Apply reinforcement learning adjustments
        weights = self.feedback.get_weights()

        # Risk adjustment
        adjusted_risk = prediction["risk_score"] + weights["risk_adjustment"]

        # Add interaction penalty adjustment
        if prediction.get("extra", 0) > 0:
            adjusted_risk += weights["interaction_weight_adjustment"]

        # Clamp between 0 and 1
        adjusted_risk = max(min(adjusted_risk, 1.0), 0.0)
        prediction["risk_score"] = adjusted_risk

        # Step 3: Explanation (after RL adjustment)
        explanation, details = self.xai.explain(drugs, prediction)

        # Step 4: Save history
        history_entry = {
            "type": "polypharmacy",
            "drugs": drugs,
            "age": age,
            "risk_score": adjusted_risk,
            "interacting_pairs": prediction["interacting_pairs"],
            "explanation": explanation,
            "rl_weights_used": weights
        }
        save_history(history_entry)

        # Step 5: Return final output
        return {
            "prediction": prediction,
            "explanation": explanation,
            "details": details
        }
