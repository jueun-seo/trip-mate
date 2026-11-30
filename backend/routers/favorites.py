from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from deps import get_db
from models import Favorite, Place
from schemas import FavoriteState

router = APIRouter(prefix="/api/favorites")

PLACE_NOT_FOUND = "장소를 찾을 수 없습니다."


def ensure_place(db: Session, contentid: str) -> None:
    """있는 장소인지 확인한다. 없으면 404. (장소 전체가 아니라 키만 조회한다)

    contentid는 문자열 경로 값이라 abc · 아주 큰 수도 형식 오류가 아니라 "없는 장소"(404)다.
    """
    exists = None
    if "\x00" not in contentid:  # NUL 문자는 DB가 거부해 500이 되므로 "없는 것"으로 본다
        exists = db.scalar(select(Place.contentid).where(Place.contentid == contentid))
    if exists is None:
        raise HTTPException(404, PLACE_NOT_FOUND)


@router.get("/{contentid}", response_model=FavoriteState)
def get_favorite(contentid: str, db: Session = Depends(get_db)):
    ensure_place(db, contentid)
    favorited = db.get(Favorite, contentid) is not None
    return {"contentid": contentid, "favorited": favorited}


@router.put("/{contentid}", response_model=FavoriteState)
def add_favorite(contentid: str, db: Session = Depends(get_db)):
    ensure_place(db, contentid)
    # "넣고, 이미 있으면 그대로 둔다". 먼저 조회한 뒤 넣으면 동시에 두 번 들어올 때 기본키 오류가 날 수 있다.
    # 같은 요청을 몇 번 보내도 결과가 같고(favorited: true), 행은 기본키 덕분에 하나뿐이다.
    db.execute(insert(Favorite).values(contentid=contentid).on_conflict_do_nothing())
    db.commit()
    return {"contentid": contentid, "favorited": True}


@router.delete("/{contentid}", response_model=FavoriteState)
def remove_favorite(contentid: str, db: Session = Depends(get_db)):
    ensure_place(db, contentid)
    # 찜하지 않은 장소여도 오류가 아니라 같은 결과(favorited: false)다.
    db.execute(delete(Favorite).where(Favorite.contentid == contentid))
    db.commit()
    return {"contentid": contentid, "favorited": False}
