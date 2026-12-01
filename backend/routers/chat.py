from fastapi import APIRouter
from schemas import ChatIn
import json
from fastapi.responses import StreamingResponse

router = APIRouter(prefix='/api/chat')

def sse(data, event=None):
    text = json.dumps(data, ensure_ascii=False)

    # 마지막 단어가 들어온다면
    if event:
        return f'event: {event}\ndata: {text}\n\n'

    # 계속 단어 발행 
    return f'data: {text}\n\n'

@router.post('')
def chat(body:ChatIn):
    pieces = ['첨성대는', '신라의', '천문대에요']

    def events (): 
        for piece in pieces:
            yield sse({'text': piece})
        yield sse({}, event='done')

    return StreamingResponse(events(), media_type='text/event-stream')