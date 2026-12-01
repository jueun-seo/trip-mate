from fastapi import APIRouter, HTTPException
from schemas import AskIn, AskOut
from deps import SessionDep, ClientDep
from models import Place

router = APIRouter(prefix='/api/ask')

def text_of(response):
    texts = []
    for block in response.content:
        if block.type == 'text':
            texts.append(block.text)

    return ''.join(texts)

@router.post('', response_model=AskOut)
def ask(body: AskIn, db: SessionDep, client: ClientDep):
    place = db.get(Place, body.contentid)
    if place is None:
        raise HTTPException(status_code=404, detail='장소가 없습니다.')

    system = f"""
    너는 경주 여행 도우미야. 아래의 천마총 정보를 참고해서 사용자의 질문에 대답해줘
    이름: {place.title}
    주소: {place.addr1}
    소개: {place.overview}
    """

    response = client.messages.create(
        model='claude-haiku-5-5',
        max_tokens=1000,
        system=system,
        messages=[{'role': 'user', 'content': body.question}]
    )

    result = text_of(response)

    return {'answer': result}