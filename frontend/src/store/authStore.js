import { create } from "zustand"
import { persist } from "zustand/middleware"
import { auth_login, auth_register, setAuthToken, setUnauthorizedHandler } from "../utils/client"

// Auth state, persisted to localStorage so a refresh doesn't log the
// person out. Only `token` and `user` are persisted (see `partialize`) --
// transient UI state like `status`/`error` always starts fresh.
export const useAuthStore = create(
    persist(
        (set) => ({
            token: null,
            user: null,          // { id, username, role }
            status: "idle",       // "idle" | "loading" | "error"
            error: null,

            login: async (username, password) => {
                set({ status: "loading", error: null })
                try {
                    const data = await auth_login(username, password)
                    setAuthToken(data.access_token)
                    set({ token: data.access_token, user: data.user, status: "idle", error: null })
                    return data.user
                } catch (err) {
                    const message = err.response?.data?.message || "Incorrect username or password."
                    set({ status: "error", error: message })
                    throw err
                }
            },

            register: async (username, password) => {
                set({ status: "loading", error: null })
                try {
                    const data = await auth_register(username, password)
                    setAuthToken(data.access_token)
                    set({ token: data.access_token, user: data.user, status: "idle", error: null })
                    return data.user
                } catch (err) {
                    const message = err.response?.data?.message || "Couldn't create that account."
                    set({ status: "error", error: message })
                    throw err
                }
            },

            logout: () => {
                setAuthToken(null)
                set({ token: null, user: null, status: "idle", error: null })
            },

            clearError: () => set({ error: null }),
        }),
        {
            name: "guidely-auth",
            partialize: (state) => ({ token: state.token, user: state.user }),
        }
    )
)

// zustand's `persist` middleware rehydrates synchronously from localStorage
// (the default storage) before any component mounts, so by this point
// `getState().token` already reflects whatever was saved from a previous
// session. Push it into the axios client once here so every request after
// a page refresh is authenticated without waiting on a render.
setAuthToken(useAuthStore.getState().token)

// If any request comes back 401 (missing/expired/invalid token), clear
// auth state everywhere -- store, localStorage, and the axios header --
// in one place instead of every call site checking for it individually.
setUnauthorizedHandler(() => {
    useAuthStore.getState().logout()
})

export const selectIsAuthenticated = (state) => !!state.token
export const selectIsAdmin = (state) => state.user?.role === "admin"
export const selectUserID = (state) => state.user.id
