from database import save_history

class FeedbackAgent:
    def __init__(self):
        # Adaptive parameters for RL
        self.risk_adjustment = 0.0             # affects polypharmacy scores
        self.interaction_weight_adjustment = 0.0
        self.repurpose_score_adjustment = 0.0  # affects retrieval ranking
        self.feedback_count = 0

    def record_feedback(self, feedback_type: str, data: dict):
        """
        Store feedback & update reinforcement rules.
        """
        save_history({
            "type": "feedback",
            "feedback_type": feedback_type,
            "data": data
        })

        reward = data.get("score", 0)  # doctors give score -1 to +1

        self.feedback_count += 1

        # ### Polypharmacy RL update ###
        if feedback_type == "polypharmacy":
            self.risk_adjustment += reward * 0.05     # small safe update
            self.interaction_weight_adjustment += reward * 0.03

        # ### Repurpose RL update ###
        if feedback_type == "repurpose":
            self.repurpose_score_adjustment += reward * 0.04

        # clamp values to avoid explosion
        self.risk_adjustment = max(min(self.risk_adjustment, 0.5), -0.5)
        self.interaction_weight_adjustment = max(min(self.interaction_weight_adjustment, 0.3), -0.3)
        self.repurpose_score_adjustment = max(min(self.repurpose_score_adjustment, 0.5), -0.5)

        return {
            "message": "Feedback recorded.",
            "current_weights": {
                "risk_adjustment": self.risk_adjustment,
                "interaction_weight_adjustment": self.interaction_weight_adjustment,
                "repurpose_score_adjustment": self.repurpose_score_adjustment
            }
        }

    def get_weights(self):
        return {
            "risk_adjustment": self.risk_adjustment,
            "interaction_weight_adjustment": self.interaction_weight_adjustment,
            "repurpose_score_adjustment": self.repurpose_score_adjustment
        }
