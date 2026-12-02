import {useState} from 'react'
import {chatStream} from '../api.js'

export default function Chat() {

    const [messages, setMessages] = useState([])
    const [input, setInput] = useState('')

    async function send(e) {
        e.preventDefault()

        const question = {role: 'user', content: input}
        setMessages([...messages, question])
        setInput('')

        await chatStream([question], (text)=>{
            setMessages(() => {})
        })

        // const text = await chatStream([question])

        // const answer = {role: 'assistant', content: text}
        // setMessages([...messages, answer])
    }

    return (
        <div className='container'>
            <h1>여행 도우미</h1>
            <form action="" onSubmit={send}>
                <input type="text" value={input} onChange={(e) => { setInput(e.target.value)}}/>
                <button>보내기</button>
            </form>
            {messages.map((message, index) => {
                return <p key={index}>{message.role}: {message.content}</p>
            })}
        </div>
    )
}
