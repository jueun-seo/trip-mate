import { useState } from 'react'
import { api } from '../api.js'

function AskPlace({ contentid }) {

    const [question, setQuestion] = useState('')
    const [answer, setAnswer] = useState('')

    async function send(e) {
        e.preventDefault()

        try { 
           const data = await api('/api/ask', {
            method: 'POST', 
            body: JSON.stringify({contentid, question})
           })

           setAnswer(data.answer)
        }
        catch (e) {
            setAnswer(e.message)
        }
    }

    return(
        <form action="" onSubmit={ send }>
            <h2>이 장소에 질문하기</h2>
            <input type="text" value={question} onChange={(e) => {setQuestion(e.target.value)}}/>
            <button>확인</button>

            { answer && <p>{ answer }</p> }
        </form>
    )
}

export default AskPlace