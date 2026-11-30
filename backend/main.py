from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from routers import places

app = FastAPI(title="trip-mate")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(places.router)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    # 기본 422의 detail은 영어 배열이라 api()가 읽을 수 없다. 한국어 문자열 + 400으로 바꾼다.
    if any("contenttypeid" in err["loc"] for err in exc.errors()):
        detail = "지원하지 않는 장소 유형입니다."
    else:
        detail = "page는 1 이상, size는 1~50이어야 합니다."
    return JSONResponse(status_code=400, content={"detail": detail})


@app.get("/api/health")
def health():
    return {"status": "ok"}
