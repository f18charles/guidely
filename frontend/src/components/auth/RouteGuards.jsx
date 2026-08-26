import { Navigate, Outlet, useLocation } from "react-router-dom"
import { useAuthStore, selectIsAuthenticated, selectIsAdmin } from "../../store/authStore"

// Any logged-in user (reader or admin). Unauthenticated visitors are
// bounced to /login, remembering where they were headed so login can
// send them back.
export const RequireAuth = () => {
    const isAuthenticated = useAuthStore(selectIsAuthenticated)
    const location = useLocation()

    if (!isAuthenticated) {
        return <Navigate to="/welcome" state={{ from: location.pathname }} replace />
    }
    return <Outlet />
}

// Admin-only routes (the Admin dashboard). A logged-in reader is sent
// back to the home page rather than /login, since they *are*
// authenticated -- they just don't have permission for this page.
export const RequireAdmin = () => {
    const isAuthenticated = useAuthStore(selectIsAuthenticated)
    const isAdmin = useAuthStore(selectIsAdmin)
    const location = useLocation()

    if (!isAuthenticated) {
        return <Navigate to="/login" state={{ from: location.pathname }} replace />
    }
    if (!isAdmin) {
        return <Navigate to="/" replace />
    }
    return <Outlet />
}
