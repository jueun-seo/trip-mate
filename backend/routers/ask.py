from fastapi import APIRouter
from schemas import AskIn, AskOut
from deps import SessionDep
from models import Place

router = APIRouter(prefix='/api/ask')

@router.post('', response_model=AskOut)
def ask(body: AskIn, db: SessionDep):
    place = db.get(Place, body.contentid)

    return {'answer': place.title}