import { useCallback, useEffect, useRef, useState } from "react"
import AnswerScreen from "../components/QandA/AnswerScreen"
import QuestionBar from "../components/QandA/QuestionBar"
import { search } from "../utils/client"

const Home = () => {
    const [messages, setMessages] = useState([])
    const [conversationId, setConversationId] = useState(null)
    const [isSending, setIsSending] = useState(false)
    const bottomRef = useRef(null)

    useEffect(() => {
        bottomRef.current?.scrollIntoView({behavior: "smooth"})
    }, [messages, isSending])

    const handleAsk = useCallback(async (questionText) => {
        if (isSending) return

        const userMessage = {id: `local-${Date.now()}`, role: "user", content: questionText}
        setMessages((prev) => [...prev, userMessage])
       setIsSending(true)

       try {
        const data = await search({question: questionText, conversationId:conversationId ?? undefined})
        setConversationId(data.conversationId)
        setMessages((prev) => [...prev, {
            id: data.query_id,
            role: "assistant",
            content: data.answer,
            sources: data.sources,
            latency_ms:data.latency_ms
        }])
       } catch (err) {
        setMessages((prev) => [...prev, {
            id: `error-${Date.now()}`,
            role:"assistant",
            content:"Sorry, something went wrong answering. Please try again",
            isError: true,            
        }])
       } finally {
        setIsSending(false)
       }
    }, [isSending, conversationId])

    return (
        <div className="flex flex-col h-full min-h-0">
            <div className="flex-1 min-h-0 overflow-y-auto scrollbar-thin scrollbar-track-none scrollbar-thumb-gray-300 hover:scrollbar-thumb-gray-300">
                <AnswerScreen messages={messages} isSending={isSending} />
            </div>

            <div className="shrink-0 pt2 bt-1 bg-orange-100">
                <QuestionBar onAsk={handleAsk} disabled={isSending} />
            </div>
        </div>
    )
}

export default Home
