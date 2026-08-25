import { NavLink } from "react-router-dom"
import { MdAdd, MdDeleteOutline } from "react-icons/md"
import { useAuthStore, selectIsAdmin, selectUserID } from "../../store/authStore"

const Sidebar = ({ conversations, onDelete }) => {
    const isAdmin = useAuthStore(selectIsAdmin)

    const handleDelete = (e, item) => {
        e.preventDefault() // don't let this click also trigger the NavLink navigation
        if (window.confirm(`Delete "${item.title}"? This can't be undone.`)) {
            onDelete?.(item.id)
        }
    }
    const userID = useAuthStore(selectUserID)

    const filtered_conversations = conversations.filter(item => item.user_id === userID)

    return (
        <aside className="flex flex-col h-full min-h-0 w-80 bg-gradient-to-b from-orange-50 to-orange-500/10 shadow-lg">
            <div className="p-4">
                <NavLink
                    to="/"
                    className="flex items-center justify-center gap-2 w-full py-2.5 rounded-xl text-sm font-medium bg-orange-600 text-white hover:bg-orange-700 transition-colors"
                >
                    <MdAdd className="text-lg" /> New chat
                </NavLink>
            </div>

            <ul className="flex-1 min-h-0 overflow-y-auto px-4 space-y-1">
                {filtered_conversations.map((item) => (
                    <li key={item.id} className="group relative">
                        <NavLink
                            to={`/conversations/${item.id}`}
                            className={({ isActive }) => `
                                flex items-center gap-3 py-3 px-2 pr-8 rounded-xl text-sm font-medium
                                transition-all duration-200
                                ${isActive
                                    ? "bg-orange-700/50 text-gray-900 shadow-lg shadow-orange-900/30 border border-orange-600/50"
                                    : "text-gray-700/70 hover:text-gray-800 hover:bg-orange-800/20 hover:border hover:border-orange-700/30"
                                }
                            `}
                        >
                            {({ isActive }) => (
                                <>
                                    <span className={`w-1.5 h-1.5 rounded-full flex-shrink-0 ${isActive ? "bg-orange-400" : "bg-orange-600"}`}></span>
                                    <span className="flex-1 truncate">{item.title}</span>
                                </>
                            )}
                        </NavLink>

                        <button
                            type="button"
                            onClick={(e) => handleDelete(e, item)}
                            className="absolute right-1 top-1/2 -translate-y-1/2 p-1 opacity-0 group-hover:opacity-100 text-gray-500 hover:text-red-600 transition-opacity"
                            aria-label={`Delete ${item.title}`}
                        >
                            <MdDeleteOutline className="text-base" />
                        </button>
                    </li>
                ))}

                {conversations.length === 0 && (
                    <li className="text-xs text-gray-500/70 px-2 py-4 text-center">No conversations yet.</li>
                )}
            </ul>

            {isAdmin && (
                <NavLink className="mt-auto shrink-0 pt2 bt-1 bg-orange-600/30 text-gray-900 shadow-lg shadow-orange-900/30 border border-orange-600/50 p-2 mx-3 mb-2 rounded-lg text-center" to="/admin">Admin</NavLink>
            )}
        </aside>
    )
}

export default Sidebar