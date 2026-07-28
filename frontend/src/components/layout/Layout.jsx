import Header from "./Header"
import {Outlet} from "react-router-dom"
import Sidebar from "./Sidebar"

const Layout = () => {
    return (
        <div className="h-screen flex flex-col bg-gray50/50 to white">
            <Header />
            <div className="flex flex-1 overflow-hidden">
                <Sidebar />
                <main className="flex-1 overflow-y-auto p-6 bg-gradient-to-br from gray-50/50 to white">
                    <div className="max-w-7xl mx-auto">
                        <Outlet />
                    </div>
                </main>
            </div>
        </div>
    )
}

export default Layout