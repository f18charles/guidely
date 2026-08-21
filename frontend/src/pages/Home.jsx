// pages/Home.jsx
import { useCallback, useEffect, useRef, useState } from "react"
import { useNavigate, useOutletContext, useParams } from "react-router-dom"
import AnswerScreen from "../components/QandA/AnswerScreen"
import QuestionBar from "../components/QandA/QuestionBar"
import { conversation_fetch, search } from "../utils/client"

const NEAR_BOTTOM_THRESHOLD_PX = 120

const Home = () => {
    const { conversationId: routeConversationId } = useParams()
    const navigate = useNavigate()
    const { refreshConversations } = useOutletContext()

    const [messages, setMessages] = useState([])
    // the id whose data is *currently loaded* into `messages` -- kept separate
    // from the URL param so we can tell "already have this one in memory"
    // apart from "URL just changed, need to fetch"
    const [loadedConversationId, setLoadedConversationId] = useState(null)
    const [isSending, setIsSending] = useState(false)
    const [isLoadingConversation, setIsLoadingConversation] = useState(!!routeConversationId)
    const [loadError, setLoadError] = useState(null)
    const scrollContainerRef = useRef(null)
    const bottomRef = useRef(null)

    // Sync local state to whatever conversation the URL says we should be
    // showing -- covers clicking a different conversation in the sidebar,
    // clicking "New chat" (routeConversationId becomes undefined), and
    // landing directly on a conversation URL (refresh/bookmark).
    useEffect(() => {
        if (!routeConversationId) {
            setMessages([])
            setLoadedConversationId(null)
            setLoadError(null)
            return
        }

        // already have this conversation's data locally -- e.g. we just
        // created it in handleAsk and synced the URL to match. Skip the
        // refetch so a fresh answer's typewriter animation isn't interrupted.
        if (routeConversationId === loadedConversationId) {
            return
        }

        let cancelled = false

        async function load() {
            setIsLoadingConversation(true)
            setLoadError(null)
            try {
                const detail = await conversation_fetch(routeConversationId)
                if (cancelled) return
                setLoadedConversationId(detail.id)
                setMessages(
                    detail.messages.map((msg) => ({
                        id: msg.id,
                        role: msg.type === "question" ? "user" : "assistant",
                        content: msg.content,
                        sources: msg.sources,
                        latency_ms: msg.latency_ms,
                        // no justArrived flag here on purpose -- loaded history
                        // renders instantly, it never replays the typewriter
                    }))
                )
            } catch (err) {
                if (cancelled) return
                setLoadError("Couldn't load this conversation.")
                setMessages([])
            } finally {
                if (!cancelled) setIsLoadingConversation(false)
            }
        }

        load()
        return () => { cancelled = true }
    }, [routeConversationId, loadedConversationId])

    // Always jump to the bottom right after the person sends a question --
    // that's an explicit action, so it should always bring the new message
    // into view regardless of where they'd scrolled to.
    useEffect(() => {
        const last = messages[messages.length - 1]
        if (last?.role === "user") {
            bottomRef.current?.scrollIntoView({ behavior: "smooth" })
        }
    }, [messages])

    // Follow the answer as it grows (typewriter reveal, "Thinking..." -> real
    // answer swap) but only while already near the bottom, so it doesn't rip
    // the view away from someone who scrolled up to read earlier messages.
    useEffect(() => {
        const container = scrollContainerRef.current
        if (!container || typeof ResizeObserver === "undefined") return

        const observer = new ResizeObserver(() => {
            const distanceFromBottom = container.scrollHeight - container.scrollTop - container.clientHeight
            if (distanceFromBottom < NEAR_BOTTOM_THRESHOLD_PX) {
                bottomRef.current?.scrollIntoView({ behavior: "smooth" })
            }
        })

        observer.observe(container)
        return () => observer.disconnect()
    }, [])

    const handleAsk = useCallback(async (questionText) => {
        if (isSending) return // guard against overlapping requests

        const userMessage = { id: `local-${Date.now()}`, role: "user", content: questionText }
        setMessages((prev) => [...prev, userMessage])
        setIsSending(true)

        try {
            const data = await search({ question: questionText, conversation_id: loadedConversationId ?? undefined })
            const isNewConversation = !loadedConversationId

            setLoadedConversationId(data.conversation_id)
            setMessages((prev) => [...prev, {
                id: data.query_id,
                role: "assistant",
                content: data.answer,
                sources: data.sources,
                latency_ms: data.latency_ms,
                justArrived: true, // drives the typewriter effect -- only true for answers that arrive live this session
            }])

            // keep the URL in sync so the conversation is bookmarkable, matches
            // the sidebar link, and survives a page refresh
            if (isNewConversation) {
                navigate(`/conversations/${data.conversation_id}`, { replace: true })
            }

            refreshConversations?.() // sidebar title/order may have changed
        } catch (err) {
            setMessages((prev) => [...prev, {
                id: `error-${Date.now()}`,
                role: "assistant",
                content: "Sorry, something went wrong answering that. Please try again.",
                isError: true,
            }])
        } finally {
            setIsSending(false)
        }
    }, [isSending, loadedConversationId, navigate, refreshConversations])

    return (
        <div className="flex flex-col h-full min-h-0">
            <div ref={scrollContainerRef} className="flex-1 min-h-0 overflow-y-auto scrollbar-thin scrollbar-track-none scrollbar-thumb-gray-300 hover:scrollbar-thumb-gray-300">
                {isLoadingConversation ? (
                    <div className="flex items-center justify-center h-full text-orange-700/50 text-sm">
                        Loading conversation...
                    </div>
                ) : loadError ? (
                    <div className="flex items-center justify-center h-full text-red-600 text-sm">
                        {loadError}
                    </div>
                ) : (
                    <AnswerScreen messages={messages} isSending={isSending} />
                )}
                <div ref={bottomRef} />
            </div>

            <div className="shrink-0 pt2 bt-1 bg-orange-100">
                <QuestionBar onAsk={handleAsk} disabled={isSending || isLoadingConversation} />
            </div>
        </div>
    )
}

export default Home