from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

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


class Trip(Base):
    """여행 일정. spec/trips.md"""

    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(50))
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)

    # 담긴 장소: day 오름차순, 같은 날은 담은 순서(id)
    places: Mapped[list["TripPlace"]] = relationship(
        order_by="TripPlace.day, TripPlace.id",
        cascade="all, delete-orphan",
        passive_deletes=True,  # 일정을 지우면 담긴 장소는 DB의 ON DELETE CASCADE가 지운다
    )


class TripPlace(Base):
    """일정의 "며칠째"에 담긴 장소."""

    __tablename__ = "trip_places"
    __table_args__ = (
        UniqueConstraint("trip_id", "day", "contentid", name="uq_trip_places_trip_day_contentid"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    trip_id: Mapped[int] = mapped_column(ForeignKey("trips.id", ondelete="CASCADE"))
    contentid: Mapped[str] = mapped_column(ForeignKey("places.contentid"))
    day: Mapped[int] = mapped_column(Integer)

    place: Mapped[Place] = relationship()


class Favorite(Base):
    """찜한 장소. 행이 있으면 찜, 없으면 찜 아님. 로그인이 없어 모두가 같이 쓴다. spec/favorites.md"""

    __tablename__ = "favorites"

    contentid: Mapped[str] = mapped_column(ForeignKey("places.contentid"), primary_key=True)
