import axios from 'axios';

export const api = axios.create({
    baseURL: "http://localhost:8000",
    headers: {
        "Content-Type": "application/json",
    },
    timeout: 10000
})

const documents_fetch = async () => {
    try {
        const response = await api.get('/documents')
        console.log(response.data)
    } catch (error) {
        console.error("request failed", error.message)
    }
}

const document_fetch = async (id) => {
    try {
        const response = await api.get(`documents/${id}/chunks`)
        console.log(response.data)
    } catch (error) {
        console.error("request failed", error.message)
    }
}

document_fetch("3263daf7981a8a2e989e83b36f693a0eff71e8de")