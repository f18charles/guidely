import { NavLink } from "react-router-dom";

const Sidebar = () => {
    const navItems = [
        { label: "Test question and answer 1", path: "/" },
        { label: "Test question and answer 2", path: "/accounts" },
        { label: "Test question and answer 3", path: "/budget" },
        { label: "Test question and answer 4", path: "/goals" },
        { label: "Test question and answer 5", path: "/transactions" },
    ];

    return (
        <aside className="flex flex-col h-full min-h-0 w-80 bg-gradient-to-b from-orange-50 to-orange-500/10 shadow-lg">
            <nav className="p-4 space-y-1">
                {navItems.map((item) => {
                    return (
                        <NavLink
                            key={item.path}
                            to={item.path}
                            className={({ isActive }) => `
                                flex items-center gap-3 py-3 rounded-xl text-sm font-medium
                                transition-all duration-200
                                ${isActive 
                                    ? "bg-orange-700/50 text-gray-900 shadow-lg shadow-orange-900/30 border border-orange-600/50" 
                                    : "text-gray-700/70 hover:text-gray-800 hover:bg-orange-800/50 hover:border hover:border-emerald-700/30"
                                }
                            `}
                        >
                            <span className={`w-1.5 h-1.5 rounded-full ${({ isActive }) => isActive ? 'bg-orange-400' : 'bg-orange-600'}`}></span>
                            {item.label}
                        </NavLink>
                    );
                })}
            </nav>
            <NavLink className={`mt-auto shrink-0 pt2 bt-1 bg-orange-600/30 text-gray-900 shadow-lg shadow-orange-900/30 border border-orange-600/50 p-2 mx-3 mb-2 rounded-lg`} to="admin" >Admin</NavLink>
        </aside>
    );
};

export default Sidebar;