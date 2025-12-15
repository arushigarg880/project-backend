from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any
from agents.retrieval_agent import RetrievalAgent
from database import save_history
from api.auth import require_role


router = APIRouter()
retriever = RetrievalAgent()

class RepurposeReq(BaseModel):
    disease: str
    constraints: List[str] | None = None
    top_k: int | None = 5

class DrugScore(BaseModel):
    drug: str
    score: float

class RepurposeResp(BaseModel):
    top_drugs: List[DrugScore]
    explanation: str
    notes: str | None = None

@router.post("/", response_model=RepurposeResp, dependencies=[Depends(require_role(["researcher"]))])

def repurpose(req: RepurposeReq):
    if not req.disease:
        raise HTTPException(status_code=400, detail="Disease name required")

    results = retriever.retrieve(req.disease, top_k=req.top_k or 5)

    top_drugs = [DrugScore(drug=name, score=round(score, 4)) for name, score in results]

    explanation = (
        f"Retrieved {len(top_drugs)} candidate drugs for '{req.disease}' using vector similarity. "
        f"These candidates are algorithmically similar based on embeddings."
    )

    # Save to history
    save_history({
        "type": "repurpose",
        "disease": req.disease,
        "constraints": req.constraints,
        "top_drugs": [{ "drug": d.drug, "score": d.score } for d in top_drugs],
        "explanation": explanation
    })

    return RepurposeResp(
        top_drugs=top_drugs,
        explanation=explanation,
        notes="Results are retrieved from CureNova Repurposing Engine (FAISS or fallback)"
    )
