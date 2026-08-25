import { Link, useNavigate } from 'react-router-dom';
import { MdLogout, MdOutlineAccountCircle } from "react-icons/md";
import { useState } from 'react';
import { useAuthStore } from '../../store/authStore';

const Header = () => {
    const [menuOpen, setMenuOpen] = useState(false);
    const user = useAuthStore((s) => s.user);
    const logout = useAuthStore((s) => s.logout);
    const navigate = useNavigate();

    const handleLogout = () => {
        setMenuOpen(false);
        logout();
        navigate('/login', { replace: true });
    };

    return (
        <header className="w-full bg-orange-50 backdrop-blur-sm border-b border-emerald-100/50 shadow-sm sticky top-0 z-50">
            <nav className="px-6 py-3 flex items-center justify-between">
                <span className="w-24" /> {/* balances the account menu so the logo stays centered */}

                {/* Logo */}
                <Link to="/" className="flex items-center group border-t-2 border-l-2 p-3 border-orange-700 shadow-sm rounded-4xl">
                    <span className="text-3xl font-bold bg-gradient-to-b from-orange-900 to-orange-400 bg-clip-text text-transparent">
                        iKnow
                    </span>
                </Link>

                {user ? (
                    <div className="relative w-24 flex justify-end">
                        <button
                            type="button"
                            onClick={() => setMenuOpen((open) => !open)}
                            className="flex items-center gap-2 text-sm text-orange-900/80 hover:text-orange-900 transition-colors"
                        >
                            <MdOutlineAccountCircle className="text-2xl" />
                            <span className="hidden sm:inline max-w-[8rem] truncate">{user.username}</span>
                        </button>

                        {menuOpen && (
                            <div className="absolute right-0 top-full mt-2 w-48 bg-white border border-orange-100 rounded-xl shadow-lg py-2 z-50">
                                <div className="px-4 py-1.5 text-xs text-gray-500">
                                    Signed in as <span className="font-medium text-gray-700">{user.username}</span>
                                    <div className="mt-0.5 inline-block ml-1 px-1.5 py-0.5 rounded bg-orange-100 text-orange-800 text-[10px] uppercase tracking-wide">
                                        {user.role}
                                    </div>
                                </div>
                                <button
                                    type="button"
                                    onClick={handleLogout}
                                    className="w-full flex items-center gap-2 px-4 py-2 text-sm text-gray-700 hover:bg-orange-50 transition-colors"
                                >
                                    <MdLogout className="text-base" /> Log out
                                </button>
                            </div>
                        )}
                    </div>
                ) : (
                    <span className="w-24" />
                )}
            </nav>
        </header>
    );
};

export default Header;
