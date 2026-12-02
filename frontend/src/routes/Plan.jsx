import { useState } from 'react'
import { api } from '../api.js'

function Plan() {

    const [request, setRequest] = useState('')
    const [plan, setPlan] = useState(null)
    const [loading, setLoading] = useState(false)

    async function send(e) {
        e.preventDefault()

        setLoading(true)
        setPlan(null)

        const data = await api('/api/plan', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({request: request})
        })
        setPlan(data)
        setLoading(false)
    }

    return (
        <div className='container'>
            <form onSubmit={ send }>
                <input 
                    type="text" 
                    value={ request } 
                    onChange={(e)=>{ setRequest(e.target.value) }}
                />
                <button disabled={ loading }>{ loading? '계획짜는중..': '제출' }</button>
            </form>

            {/* 화면에 plan 출력*/}

            { plan && (
                <div>
                    <h2>{ plan.title }</h2>
                    { plan.days.map((day) => (
                        <div key={ day.day }>
                            <h3>{ day.day }일차</h3>
                            { day.stops.map((stop) => (
                                <p key={ stop.contentid }>
                                    { stop.time } { stop.title } - { stop.reason }
                                </p>
                            )) }
                        </div>
                    )) }
                </div>
            )}

        </div>
    )
}

export default Plan
