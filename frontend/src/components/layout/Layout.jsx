import { Outlet } from "react-router-dom";
import Header from "./Header";
import Sidebar from "./Sidebar";
import { useEffect, useState } from "react";
import { conversations_fetch } from "../../utils/client";

const Layout = () => {
    const [conversations, setConversations] = useState([])

    useEffect(() => {
        const get_convos = async () => {
            const data = await conversations_fetch()
            setConversations(data)
        }
        get_convos()
    }, [conversations])

    return (
        <div className="h-screen flex flex-col bg-gray-50/50">
            <Header />
            <div className="flex flex-1 overflow-hidden">
                <Sidebar conversations={conversations}/>
                <main className="flex-1 overflow-y-auto pt-4 px-4 bg-orange-100 to-white">
                    <div className="max-w-7xl mx-auto h-full">
                        <Outlet />
                    </div>
                </main>
            </div>
        </div>
    )
}

export default Layout