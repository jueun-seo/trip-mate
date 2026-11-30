import json
from pathlib import Path

from sqlalchemy import select

from database import SessionLocal
from models import Place

PLACES_JSON = Path(__file__).resolve().parent.parent / "data" / "places.json"


def seed():
    items = json.loads(PLACES_JSON.read_text(encoding="utf-8"))
    with SessionLocal() as db:
        exists = set(db.scalars(select(Place.contentid)))
        new = [
            Place(**{k: (item.get(k) or None) for k in Place.__table__.columns.keys()})
            for item in items
            if item["contentid"] not in exists
        ]
        db.add_all(new)
        db.commit()
        print(f"새로 넣은 장소 {len(new)}곳 (전체 {len(items)}곳)")


if __name__ == "__main__":
    seed()
