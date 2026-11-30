from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import AfterValidator
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from deps import get_db
from models import Place
from schemas import PlaceDetail, PlaceListResponse

router = APIRouter(prefix="/api/places")

Q_MAX_LENGTH = 50


def clean_q(value: str | None) -> str | None:
    """앞뒤 공백을 지운다. 비면 "검색 안 함"(None). 길이는 공백을 지운 뒤에 잰다."""
    if value is None:
        return None
    value = value.strip()
    if not value:
        return None
    if len(value) > Q_MAX_LENGTH:
        raise ValueError("검색어가 너무 깁니다.")  # 메시지는 main.py 핸들러가 정한다
    return value


def like_pattern(q: str) -> str:
    """%, _ 를 와일드카드가 아니라 글자 그대로 찾게 이스케이프한다."""
    escaped = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


@router.get("", response_model=PlaceListResponse)
def list_places(
    contenttypeid: Literal["12", "14", "15", "25", "28", "32", "38", "39"] | None = None,
    q: Annotated[str | None, AfterValidator(clean_q)] = None,
    page: int = Query(1, ge=1, le=1_000_000),
    size: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
):
    query = select(Place)
    if contenttypeid is not None:
        query = query.where(Place.contenttypeid == contenttypeid)
    if q is not None:
        query = query.where(Place.title.ilike(like_pattern(q), escape="\\"))

    total = db.scalar(select(func.count()).select_from(query.subquery()))
    items = db.scalars(
        query.order_by(Place.contentid).offset((page - 1) * size).limit(size)
    ).all()
    return {"total": total, "page": page, "size": size, "items": items}


@router.get("/{contentid}", response_model=PlaceDetail)
def get_place(contentid: str, db: Session = Depends(get_db)):
    # contentid는 문자열이라 abc · 아주 큰 수도 형식 오류가 아니라 "없는 장소"(404)다.
    place = db.get(Place, contentid)
    if place is None:
        raise HTTPException(status_code=404, detail="장소를 찾을 수 없습니다.")
    return place
