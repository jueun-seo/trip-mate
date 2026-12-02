from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from routers import favorites, places, trips, ask, chat, plan

app = FastAPI(title="trip-mate")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(places.router)
app.include_router(trips.router)
app.include_router(favorites.router)
app.include_router(ask.router)
app.include_router(chat.router)
app.include_router(plan.router)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    # 기본 422의 detail은 영어 배열이라 api()가 읽을 수 없다. 한국어 문자열 + 400으로 바꾼다.
    # places 전용 메시지는 /api/places에서만 쓴다. 다른 기능의 오류에는 일반 메시지.
    if not request.url.path.startswith("/api/places"):
        detail = "요청 값이 올바르지 않습니다."
    elif any("contenttypeid" in err["loc"] for err in exc.errors()):
        detail = "지원하지 않는 장소 유형입니다."
    elif any("q" in err["loc"] for err in exc.errors()):
        detail = "검색어는 50자 이하여야 합니다."
    else:
        detail = "page는 1~1000000, size는 1~50이어야 합니다."
    return JSONResponse(status_code=400, content={"detail": detail})


@app.get("/api/health")
def health():
    return {"status": "ok"}
