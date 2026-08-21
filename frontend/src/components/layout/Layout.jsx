import { Outlet, useLocation, useNavigate } from "react-router-dom"
import Header from "./Header"
import Sidebar from "./Sidebar"
import { useCallback, useEffect, useState } from "react"
import { conversation_delete, conversations_fetch } from "../../utils/client"

const Layout = () => {
    const [conversations, setConversations] = useState([])
    const navigate = useNavigate()
    const location = useLocation()

    const refreshConversations = useCallback(async () => {
        try {
            const data = await conversations_fetch()
            setConversations(data ?? [])
            console.log(data)
        } catch (err) {
            console.error("Failed to load conversations", err.message)
        }
    }, [])

    useEffect(() => {
        refreshConversations()
    }, [refreshConversations])

    const handleDeleteConversation = useCallback(async (id) => {
        try {
            await conversation_delete(id)
            setConversations((prev) => prev.filter((c) => c.id !== id))
            // if the conversation being viewed right now was the one deleted, bounce back to a fresh chat
            if (location.pathname === `/conversations/${id}`) {
                navigate("/")
            }
        } catch (err) {
            console.error("Failed to delete conversation", err.message)
        }
    }, [location.pathname, navigate])

    return (
        <div className="h-screen flex flex-col bg-gray-50/50">
            <Header />
            <div className="flex flex-1 overflow-hidden">
                <Sidebar conversations={conversations} onDelete={handleDeleteConversation} />
                <main className="flex-1 overflow-y-auto pt-4 px-4 bg-orange-100 to-white">
                    <div className="max-w-7xl mx-auto h-full">
                        <Outlet context={{ refreshConversations }} />
                    </div>
                </main>
            </div>
        </div>
    )
}

export default Layout