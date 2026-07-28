import { Link, useNavigate } from 'react-router-dom';
import { MdLogout } from "react-icons/md";
import { useState } from 'react';

const Header = () => {
    return (
        <header className="w-full bg-white/95 backdrop-blur-sm border-b border-emerald-100/50 shadow-sm sticky top-0 z-50">
            <nav className="px-6 py-3 flex items-center justify-center">
                {/* Logo */}
                <Link to="/" className="flex items-center group">
                    <span className="text-3xl font-bold bg-gradient-to-r from-emerald-700 to-emerald-500 bg-clip-text text-transparent">
                        iKnow
                    </span>
                </Link>
            </nav>
        </header>
    );
};

export default Header;