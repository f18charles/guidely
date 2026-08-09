import axios from 'axios';

const api = axios.create({
    baseURL: "http://localhost:8000",
    headers: {
        "Content-Type": "application/json",
    },
    timeout: 10000
})


// document endpoints
export const documents_upload = async (formData) => {
    try {
        const response = await api.post('/documents/upload', formData, {
            headers: {"Content-Type": "multipart/form-data"}
        })
        return response.data
    } catch (error) {
        console.error("request failed", "failed to upload")
    }
}

export const documents_fetch = async () => {
    try {
        const response = await api.get('/documents')
        return response.data
    } catch (error) {
        console.error("request failed", error.message)
    }
}

export const document_single_fetch = async (id) => {
    try {
        const response = await api.get(`/documents/${id}/chunks`)
        return response.data
    } catch (error) {
        console.error("request failed", error.message)
    }
}


export const document_delete = async (id) => {
    try {
        const response = await api.delete(`/documents/${id}`)
        return response.data
    } catch (error) {
        console.error("deletion failed", error.message)
    }
}

// search endpoint
export const search = async (payload) => {
    try {
        const response = await api.post("/search/query", payload)
        return response.data
    } catch (error) {
        console.error("search could not be completed", error.message)
    }
}
