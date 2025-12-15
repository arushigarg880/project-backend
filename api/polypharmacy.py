from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any

from agents.orchestrator import Orchestrator
from api.auth import require_role   # correctly imports JWT validator

router = APIRouter()
orc = Orchestrator()


class PolyReq(BaseModel):
    drugs: List[str]
    age: int | None = None


class InteractionPair(BaseModel):
    drug_a: str
    drug_b: str
    reason: str


class PolyResp(BaseModel):
    risk_score: float
    severity: str
    interacting_pairs: List[InteractionPair]
    explanation: str
    details: Dict[str, Any]


@router.post(
    "/",
    response_model=PolyResp,
    dependencies=[Depends(require_role(["doctor", "patient"]))]
)
async def check_polypharmacy(req: PolyReq):

    if len(req.drugs) < 1:
        raise HTTPException(status_code=400, detail="Provide at least one drug")

    result = orc.run_polypharmacy(req.drugs, age=req.age)
    pred = result["prediction"]

    if pred["risk_score"] >= 0.7:
        severity = "high"
    elif pred["risk_score"] >= 0.4:
        severity = "medium"
    else:
        severity = "low"

    pairs = [
        InteractionPair(drug_a=a, drug_b=b, reason=r)
        for (a, b, r) in pred["interacting_pairs"]
    ]

    return PolyResp(
        risk_score=round(pred["risk_score"], 3),
        severity=severity,
        interacting_pairs=pairs,
        explanation=result["explanation"],
        details=result["details"]
    )
