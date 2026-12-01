from database import SessionLocal

import anthropic
from fastapi import Depends
from typing import Annotated
from sqlalchemy.orm import Session

from config import settings

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

SessionDep = Annotated[Session, Depends(get_db)]

client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

def get_client():
    return client

ClientDep = Annotated[anthropic.Anthropic, Depends(get_client)]