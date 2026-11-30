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


class PlaceListResponse(BaseModel):
    total: int
    page: int
    size: int
    items: list[PlaceItem]
