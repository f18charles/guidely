import axios from 'axios';

const api = axios.create({
    baseURL: "http://localhost:8000",
    timeout: 10000
    // No global Content-Type here on purpose: JSON requests get it
    // automatically from axios, and multipart/form-data (uploads) needs
    // its own boundary that a fixed default header would clobber.
})

// --- auth wiring -------------------------------------------------------
// Kept here (rather than importing the Zustand store directly) to avoid a
// circular import: the auth store needs `auth_login`/`auth_register` from
// this file, so this file can't also import the store. Instead, the store
// calls `setAuthToken`/`setUnauthorizedHandler` to stay in sync.

let authToken = null
let unauthorizedHandler = null

export const setAuthToken = (token) => {
    authToken = token
}

export const setUnauthorizedHandler = (handler) => {
    unauthorizedHandler = handler
}

api.interceptors.request.use((config) => {
    if (authToken) {
        config.headers.Authorization = `Bearer ${authToken}`
    }
    return config
})

api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            unauthorizedHandler?.()
        }
        return Promise.reject(error)
    }
)

// auth endpoints
export const auth_register = async (username, password) => {
    try {
        const response = await api.post('/auth/register', { username, password })
        return response.data
    } catch (error) {
        console.error("registration failed", error.message)
        throw error
    }
}

export const auth_login = async (username, password) => {
    try {
        const response = await api.post('/auth/login', { username, password })
        return response.data
    } catch (error) {
        console.error("login failed", error.message)
        throw error
    }
}

export const auth_me = async () => {
    try {
        const response = await api.get('/auth/me')
        return response.data
    } catch (error) {
        console.error("request failed", error.message)
        throw error
    }
}

// document endpoints
export const documents_upload = async (formData) => {
    try {
        const response = await api.post('/documents/upload', formData, {
            headers: { "Content-Type": "multipart/form-data" }
        })
        return response.data
    } catch (error) {
        console.error("upload failed", error.message)
        throw error
    }
}

export const documents_fetch = async () => {
    try {
        const response = await api.get('/documents')
        return response.data
    } catch (error) {
        console.error("request failed", error.message)
        throw error
    }
}

export const document_single_fetch = async (id) => {
    try {
        const response = await api.get(`/documents/${id}/chunks`)
        return response.data
    } catch (error) {
        console.error("request failed", error.message)
        throw error
    }
}

export const document_content_fetch = async (id) => {
    try {
        const response = await api.get(`/documents/${id}/content`)
        return response.data
    } catch (error) {
        console.error("request failed", error.message)
        throw error
    }
}

export const document_update = async (id, content) => {
    try {
        const response = await api.patch(`/documents/${id}`, { content })
        return response.data
    } catch (error) {
        console.error("update failed", error.message)
        throw error
    }
}

export const document_replace = async (id, file) => {
    try {
        const formData = new FormData();
        formData.append("file", file);
        const response = await api.post(`/documents/${id}/replace`, formData, {
            headers: { "Content-Type": "multipart/form-data" }
        })
        return response.data
    } catch (error) {
        console.error("replace failed", error.message)
        throw error
    }
}

export const reindex_all = async () => {
    try {
        const response = await api.post('/documents/reindex')
        return response.data
    } catch (error) {
        console.error("reindex failed", error.message)
        throw error
    }
}

export const document_delete = async (id) => {
    try {
        const response = await api.delete(`/documents/${id}`)
        return response.data
    } catch (error) {
        console.error("deletion failed", error.message)
        throw error
    }
}

// search endpoint
export const search = async (payload) => {
    try {
        const response = await api.post("/search/query", payload)
        return response.data
    } catch (error) {
        console.error("search could not be completed", error.message)
        throw error
    }
}

// conversations
export const conversations_fetch = async () => {
    try {
        const response = await api.get("/conversations")
        return response.data
    } catch (error) {
        console.error("Couldn't find conversation", error.message)
        throw error
    }
}

export const conversation_fetch = async (id) => {
    try {
        const response = await api.get(`/conversations/${id}`)
        return response.data
    } catch (error) {
        console.error("Couldn't find conversation", error.message)
        throw error
    }
}

export const conversation_delete = async (id) => {
    try {
        const response = await api.delete(`/conversations/${id}`)
        return response.data
    } catch (error) {
        console.error("Couldn't delete conversation", error.message)
        throw error
    }
}
