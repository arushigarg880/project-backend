from fastapi import APIRouter, HTTPException,Depends
from pydantic import BaseModel
from agents.feedback_agent import FeedbackAgent
from api.auth import require_role


router = APIRouter()
feedback_agent = FeedbackAgent()

class PolyFeedback(BaseModel):
    drugs: list[str]
    doctor_notes: str
    score: float  # -1 (bad model output) to +1 (excellent)

class RepurposeFeedback(BaseModel):
    disease: str
    suggested_drug: str
    researcher_notes: str
    score: float  # -1 to +1


@router.post("/polypharmacy", dependencies=[Depends(require_role(["doctor"]))])

def feedback_polypharmacy(data: PolyFeedback):
    if not (-1 <= data.score <= 1):
        raise HTTPException(status_code=400, detail="score must be between -1 and 1")

    return feedback_agent.record_feedback("polypharmacy", data.dict())


@router.post("/repurpose", dependencies=[Depends(require_role(["researcher"]))])

def feedback_repurpose(data: RepurposeFeedback):
    if not (-1 <= data.score <= 1):
        raise HTTPException(status_code=400, detail="score must be between -1 and 1")

    return feedback_agent.record_feedback("repurpose", data.dict())


@router.get("/weights")
def get_current_weights():
    return feedback_agent.get_weights()
