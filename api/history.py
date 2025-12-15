from fastapi import APIRouter,Depends
from database import get_history
from api.auth import require_role


router = APIRouter()

@router.get("/", dependencies=[Depends(require_role(["researcher"]))])

def all_history():
    return {"history": get_history()}
