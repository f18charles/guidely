import axios from 'axios';

export const api = axios.create({
    baseURL: "http://localhost:8000",
    headers: {
        "Content-Type": "application/json",
    },
    timeout: 10000
})


// document endpoints
const documents_upload = async (payload) => {
    try {
        const response = await api.post('/documents/upload', payload)
        return response.data
    } catch (error) {
        console.error("request failed", error.message)
    }
}

const documents_fetch = async () => {
    try {
        const response = await api.get('/documents')
        return response.data
    } catch (error) {
        console.error("request failed", error.message)
    }
}

const document_single_fetch = async (id) => {
    try {
        const response = await api.get(`/documents/${id}/chunks`)
        return response.data
    } catch (error) {
        console.error("request failed", error.message)
    }
}


const document_delete = async (id) => {
    try {
        const response = await api.delete(`/documents/${id}`)
        return response.data
    } catch (error) {
        console.error("deletion failed", error.message)
    }
}

// search endpoint
const search = async (payload) => {
    try {
        const response = await api.post("/search/query", payload)
        return response.data
    } catch (error) {
        console.error("search could not be completed", error.message)
    }
}

