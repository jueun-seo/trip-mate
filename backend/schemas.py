from pydantic import BaseModel, ConfigDict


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
