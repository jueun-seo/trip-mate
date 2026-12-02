from datetime import date

from pydantic import BaseModel, ConfigDict
from typing import Literal


class PlaceItem(BaseModel):
    """목록 item. overview는 목록에 넣지 않는다."""

    model_config = ConfigDict(from_attributes=True)

    contentid: str
    contenttypeid: str
    title: str
    addr1: str | None
    firstimage: str | None
    cpyrhtDivCd: str | None
    mapx: str
    mapy: str
    modifiedtime: str


class PlaceDetail(PlaceItem):
    """상세. 목록 item 필드에 overview만 더한다."""

    overview: str


class PlaceListResponse(BaseModel):
    total: int
    page: int
    size: int
    items: list[PlaceItem]


class TripPlaceOut(BaseModel):
    """일정에 담긴 장소 하나. place는 목록 item과 같은 필드."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    day: int
    place: PlaceItem


class TripOut(BaseModel):
    """일정 하나(담긴 장소 포함)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    start_date: date
    end_date: date
    places: list[TripPlaceOut]


class TripSummary(BaseModel):
    """일정 목록의 한 줄."""

    id: int
    title: str
    start_date: date
    end_date: date
    place_count: int


class FavoriteState(BaseModel):
    """찜 상태. GET · PUT · DELETE가 모두 이 모양을 돌려준다."""

    contentid: str
    favorited: bool

class AskIn(BaseModel):
    contentid: str
    question: str

class AskOut(BaseModel):
    answer: str

class ChatMessage(BaseModel):
    role: Literal['user', 'assistant']
    content: str

class ChatIn(BaseModel):
    messages: list[ChatMessage]


class PlanIn(BaseModel):
    request: str

class PlanStop(BaseModel):
    time: str
    title: str
    reason: str
    contentid: str

class PlanDay(BaseModel):
    day: int
    stops: list[PlanStop]

class PlanOut(BaseModel):
    title: str
    days: list[PlanDay]