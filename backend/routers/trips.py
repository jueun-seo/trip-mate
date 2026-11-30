import re
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Body, Depends, HTTPException, Response
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload, selectinload

from deps import get_db
from models import Place, Trip, TripPlace
from schemas import TripOut, TripPlaceOut, TripSummary

router = APIRouter(prefix="/api/trips")

TITLE_MAX = 50
MAX_DAYS = 30
MAX_ID = 2**31 - 1  # Integer 기본키의 최댓값. 넘으면 "없는 것"으로 본다
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")

TRIP_NOT_FOUND = "일정을 찾을 수 없습니다."
PLACE_NOT_FOUND = "장소를 찾을 수 없습니다."
ITEM_NOT_FOUND = "담은 장소를 찾을 수 없습니다."
TITLE_ERROR = "제목은 1~50자여야 합니다."
DATE_FORMAT_ERROR = "날짜는 YYYY-MM-DD 형식이어야 합니다."
DATE_ORDER_ERROR = "종료일은 시작일과 같거나 뒤여야 합니다."
TOO_LONG_ERROR = "일정은 최대 30일까지 만들 수 있습니다."
SHRINK_ERROR = "줄어드는 날에 담은 장소가 있어 기간을 줄일 수 없습니다."
DAY_ERROR = "며칠째는 1부터 일정 일수까지여야 합니다."
DUPLICATE_ERROR = "이미 그 날에 담은 장소입니다."


# ── 검사 도우미 ─────────────────────────────────────────

def parse_id(value: str) -> int | None:
    """경로의 아이디를 숫자로. 숫자가 아니거나 너무 크면 None(= 없는 것)."""
    if len(value) <= 10 and value.isascii() and value.isdigit() and int(value) <= MAX_ID:
        return int(value)
    return None


def parse_date(value) -> date:
    if not isinstance(value, str) or not DATE_PATTERN.match(value):
        raise HTTPException(400, DATE_FORMAT_ERROR)
    try:
        return date.fromisoformat(value)
    except ValueError:  # 2026-02-30 처럼 없는 날짜
        raise HTTPException(400, DATE_FORMAT_ERROR)


def parse_trip_body(body: dict) -> tuple[str, date, date]:
    """제목 → 날짜 형식 → 종료일 순서 → 30일 순서로 검사한다."""
    title = body.get("title")
    if not isinstance(title, str) or not 1 <= len(title.strip()) <= TITLE_MAX:
        raise HTTPException(400, TITLE_ERROR)
    start = parse_date(body.get("start_date"))
    end = parse_date(body.get("end_date"))
    if end < start:
        raise HTTPException(400, DATE_ORDER_ERROR)
    if (end - start).days + 1 > MAX_DAYS:
        raise HTTPException(400, TOO_LONG_ERROR)
    return title.strip(), start, end


def days_of(trip: Trip) -> int:
    return (trip.end_date - trip.start_date).days + 1


def load_trip(db: Session, trip_id: str) -> Trip:
    """일정을 담긴 장소(와 장소 정보)까지 불러온다. 없으면 404."""
    pk = parse_id(trip_id)
    trip = None
    if pk is not None:
        trip = db.scalar(
            select(Trip)
            .where(Trip.id == pk)
            .options(selectinload(Trip.places).joinedload(TripPlace.place))
        )
    if trip is None:
        raise HTTPException(404, TRIP_NOT_FOUND)
    return trip


# ── 일정 ────────────────────────────────────────────────

@router.post("", response_model=TripOut, status_code=201)
def create_trip(body: Annotated[dict, Body()], db: Session = Depends(get_db)):
    title, start, end = parse_trip_body(body)
    trip = Trip(title=title, start_date=start, end_date=end)
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return trip


@router.get("", response_model=list[TripSummary])
def list_trips(db: Session = Depends(get_db)):
    rows = db.execute(
        select(Trip, func.count(TripPlace.id))
        .outerjoin(TripPlace, TripPlace.trip_id == Trip.id)
        .group_by(Trip.id)
        .order_by(Trip.start_date, Trip.id)
    ).all()
    return [
        TripSummary(
            id=trip.id,
            title=trip.title,
            start_date=trip.start_date,
            end_date=trip.end_date,
            place_count=count,
        )
        for trip, count in rows
    ]


@router.get("/{trip_id}", response_model=TripOut)
def get_trip(trip_id: str, db: Session = Depends(get_db)):
    return load_trip(db, trip_id)


@router.put("/{trip_id}", response_model=TripOut)
def update_trip(trip_id: str, body: Annotated[dict, Body()], db: Session = Depends(get_db)):
    trip = load_trip(db, trip_id)  # 없는 일정이면 본문이 틀려도 404가 먼저
    title, start, end = parse_trip_body(body)

    # 기간을 줄였는데 줄어드는 날에 담긴 장소가 있으면 막는다. day는 그대로 두고 일수만 비교한다.
    new_days = (end - start).days + 1
    last_day = db.scalar(select(func.max(TripPlace.day)).where(TripPlace.trip_id == trip.id))
    if last_day is not None and last_day > new_days:
        raise HTTPException(400, SHRINK_ERROR)

    trip.title = title
    trip.start_date = start
    trip.end_date = end
    db.commit()
    return load_trip(db, str(trip.id))


@router.delete("/{trip_id}", status_code=204)
def delete_trip(trip_id: str, db: Session = Depends(get_db)):
    trip = load_trip(db, trip_id)
    db.delete(trip)  # 담긴 장소는 DB의 ON DELETE CASCADE가 같이 지운다
    db.commit()
    return Response(status_code=204)


# ── 장소 담기 · 빼기 ────────────────────────────────────

@router.post("/{trip_id}/places", response_model=TripPlaceOut, status_code=201)
def add_place(trip_id: str, body: Annotated[dict, Body()], db: Session = Depends(get_db)):
    # 확인 순서: 일정(404) → 며칠째(400) → 장소(404) → 중복(409)
    trip = load_trip(db, trip_id)

    day = body.get("day")
    if type(day) is not int or not 1 <= day <= days_of(trip):  # 불리언 · 소수 · 문자열은 안 된다
        raise HTTPException(400, DAY_ERROR)

    contentid = body.get("contentid")
    place = None
    if isinstance(contentid, str) and "\x00" not in contentid:
        place = db.get(Place, contentid)
    if place is None:
        raise HTTPException(404, PLACE_NOT_FOUND)

    duplicate = db.scalar(
        select(TripPlace.id).where(
            TripPlace.trip_id == trip.id,
            TripPlace.day == day,
            TripPlace.contentid == contentid,
        )
    )
    if duplicate is not None:
        raise HTTPException(409, DUPLICATE_ERROR)

    item = TripPlace(trip_id=trip.id, contentid=contentid, day=day)
    db.add(item)
    try:
        db.commit()
    except IntegrityError:  # 동시에 같은 장소를 담아 유니크 제약이 먼저 걸린 경우
        db.rollback()
        raise HTTPException(409, DUPLICATE_ERROR)
    db.refresh(item)
    return item


@router.delete("/{trip_id}/places/{item_id}", status_code=204)
def remove_place(trip_id: str, item_id: str, db: Session = Depends(get_db)):
    trip = load_trip(db, trip_id)
    pk = parse_id(item_id)
    item = db.get(TripPlace, pk) if pk is not None else None
    if item is None or item.trip_id != trip.id:  # 다른 일정의 항목도 "없는 것"
        raise HTTPException(404, ITEM_NOT_FOUND)
    db.delete(item)
    db.commit()
    return Response(status_code=204)
