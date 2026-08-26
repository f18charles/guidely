// pages/Login.jsx
import { useState } from "react"
import { useNavigate, useLocation } from "react-router-dom"
import { MdOutlineLock, MdOutlinePerson } from "react-icons/md"
import { useAuthStore } from "../store/authStore"

const Login = () => {
    const [mode, setMode] = useState("login") // "login" | "register"
    const [username, setUsername] = useState("")
    const [password, setPassword] = useState("")

    const login = useAuthStore((s) => s.login)
    const register = useAuthStore((s) => s.register)
    const status = useAuthStore((s) => s.status)
    const error = useAuthStore((s) => s.error)
    const clearError = useAuthStore((s) => s.clearError)

    const navigate = useNavigate()
    const location = useLocation()
    const redirectTo = location.state?.from ?? "/"

    const isLoading = status === "loading"

    const handleSubmit = async (e) => {
        e.preventDefault()
        try {
            if (mode === "login") {
                await login(username, password)
            } else {
                await register(username, password)
            }
            navigate(redirectTo, { replace: true })
        } catch {
            // error message already set in the store; nothing else to do here
        }
    }

    const switchMode = (nextMode) => {
        setMode(nextMode)
        clearError()
    }

    return (
        <div className="min-h-screen w-full flex items-center justify-center bg-gradient-to-b from-orange-50 to-orange-100/60 px-4">
            <div className="w-full max-w-sm">
                <div className="flex flex-col items-center text-center mb-8">
                    <div className="flex items-center group border-t-2 border-l-2 p-3 border-orange-700 shadow-sm rounded-4xl w-[36%]">
                        <span className="text-4xl font-bold bg-gradient-to-b from-orange-900 to-orange-400 bg-clip-text text-transparent">
                            iKnow
                        </span>
                    </div>
                    
                    <p className="text-sm text-orange-900/60 mt-1">
                        {mode === "login" ? "Sign in to continue" : "Create your account"}
                    </p>
                </div>

                <form
                    onSubmit={handleSubmit}
                    className="bg-white/80 backdrop-blur-sm border border-orange-100 shadow-lg rounded-2xl p-6 space-y-4"
                >
                    <div>
                        <label className="block text-xs font-medium text-gray-600 mb-1" htmlFor="username">
                            Username
                        </label>
                        <div className="flex items-center gap-2 border border-gray-200 rounded-xl px-3 py-2.5 focus-within:border-orange-400 transition-colors">
                            <MdOutlinePerson className="text-gray-400 text-lg shrink-0" />
                            <input
                                id="username"
                                type="text"
                                autoComplete="username"
                                value={username}
                                onChange={(e) => setUsername(e.target.value)}
                                required
                                minLength={3}
                                className="w-full outline-none text-sm bg-transparent"
                                placeholder="jane.doe"
                            />
                        </div>
                    </div>

                    <div>
                        <label className="block text-xs font-medium text-gray-600 mb-1" htmlFor="password">
                            Password
                        </label>
                        <div className="flex items-center gap-2 border border-gray-200 rounded-xl px-3 py-2.5 focus-within:border-orange-400 transition-colors">
                            <MdOutlineLock className="text-gray-400 text-lg shrink-0" />
                            <input
                                id="password"
                                type="password"
                                autoComplete={mode === "login" ? "current-password" : "new-password"}
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                required
                                minLength={8}
                                className="w-full outline-none text-sm bg-transparent"
                                placeholder="••••••••"
                            />
                        </div>
                        {mode === "register" && (
                            <p className="text-[11px] text-gray-400 mt-1">At least 8 characters.</p>
                        )}
                    </div>

                    {error && (
                        <div className="text-sm text-red-700 bg-red-50 border border-red-100 rounded-lg px-3 py-2">
                            {error}
                        </div>
                    )}

                    <button
                        type="submit"
                        disabled={isLoading}
                        className="w-full py-2.5 rounded-xl text-sm font-medium bg-orange-600 text-white hover:bg-orange-700 transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
                    >
                        {isLoading
                            ? (mode === "login" ? "Signing in..." : "Creating account...")
                            : (mode === "login" ? "Sign in" : "Create account")}
                    </button>
                </form>

                <p className="text-center text-sm text-gray-600 mt-4">
                    {mode === "login" ? (
                        <>Don't have an account?{" "}
                            <button type="button" onClick={() => switchMode("register")} className="text-orange-700 font-medium hover:underline">
                                Create one
                            </button>
                        </>
                    ) : (
                        <>Already have an account?{" "}
                            <button type="button" onClick={() => switchMode("login")} className="text-orange-700 font-medium hover:underline">
                                Sign in
                            </button>
                        </>
                    )}
                </p>
            </div>
        </div>
    )
}

export default Login
