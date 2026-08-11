import axios from 'axios';

const api = axios.create({
    baseURL: "http://localhost:8000",
    timeout: 10000
})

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
        const response = await api.patch(`/documents/${id}`, {content})
        return response.data
    } catch (error) {
        console.error("Update failed", error.message)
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