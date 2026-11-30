from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Place(Base):
    """TourAPI 경주 장소. 컬럼 이름 · 값은 places.json 그대로."""

    __tablename__ = "places"

    contentid: Mapped[str] = mapped_column(String(20), primary_key=True)
    contenttypeid: Mapped[str] = mapped_column(String(4))
    title: Mapped[str] = mapped_column(String(200))
    addr1: Mapped[str | None] = mapped_column(String(200))
    firstimage: Mapped[str | None] = mapped_column(String(300))
    cpyrhtDivCd: Mapped[str | None] = mapped_column(String(10))
    mapx: Mapped[str] = mapped_column(String(30))
    mapy: Mapped[str] = mapped_column(String(30))
    modifiedtime: Mapped[str] = mapped_column(String(20))
    overview: Mapped[str] = mapped_column(Text)
