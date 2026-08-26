import { Link, useLocation } from "react-router-dom";

const Welcome = () => {
    const location = useLocation()

    return (
        <div className="min-h-screen w-full flex items-center justify-center bg-gradient-to-b from-orange-50 to-orange-100/60 px-6">
            <div className="max-w-4xl text-center">
                {/* Logo with your original style */}
                <div className="mb-12 inline-block">
                    <div className="items-center group py-1 border-t-2 border-l-2 border-orange-700 shadow-sm rounded-4xl px-6 py-2 bg-white/50 backdrop-blur-sm">
                        <span className="text-5xl font-bold py-1 bg-gradient-to-b from-orange-900 to-orange-400 bg-clip-text text-transparent">
                            iKnow
                        </span>
                    </div>
                </div>

                {/* Main message */}
                <h1 className="text-4xl md:text-6xl font-bold leading-tight mb-8">
                    <span className="text-gray-700">that you don't know.</span>
                    <br />
                    <span className="text-gray-700">But </span>
                    <span className="relative inline-block mx-2">
                        <span className="items-center group border-t-2 border-l-2 border-orange-700 shadow-sm rounded-4xl px-4 bg-white/50 backdrop-blur-sm inline-block">
                            <span className="text-4xl md:text-5xl font-bold bg-gradient-to-b from-orange-900 to-orange-400 bg-clip-text text-transparent">
                                iKnow
                            </span>
                        </span>
                    </span>
                    <span className="text-gray-700"> knows what you need to know.</span>
                </h1>

                {/* CTA */}
                <div className="mt-10 flex flex-col sm:flex-row items-center justify-center gap-4">
                    <Link
                        to="/login"
                        state={location.state}
                        className="group relative px-8 py-4 bg-gradient-to-r from-orange-600 to-amber-500 text-white font-semibold rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 hover:scale-105 active:scale-95"
                    >
                        <span className="relative z-10">Get Started</span>
                        <div className="absolute inset-0 bg-gradient-to-r from-orange-700 to-amber-600 rounded-xl opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
                    </Link>
                </div>
            </div>
        </div>
    );
};

export default Welcome;