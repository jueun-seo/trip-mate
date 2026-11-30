from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from deps import get_db
from models import Place
from schemas import PlaceListResponse

router = APIRouter(prefix="/api/places")


@router.get("", response_model=PlaceListResponse)
def list_places(
    contenttypeid: Literal["12", "14", "15", "25", "28", "32", "38", "39"] | None = None,
    page: int = Query(1, ge=1, le=1_000_000),
    size: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
):
    query = select(Place)
    if contenttypeid is not None:
        query = query.where(Place.contenttypeid == contenttypeid)

    total = db.scalar(select(func.count()).select_from(query.subquery()))
    items = db.scalars(
        query.order_by(Place.contentid).offset((page - 1) * size).limit(size)
    ).all()
    return {"total": total, "page": page, "size": size, "items": items}
