from sqlalchemy import func, select

from database import SessionLocal
from models import Place


def test_시드데이터는_638곳():
    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(Place)) == 638
