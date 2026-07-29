// pages/Admin.jsx
import { useState, useCallback } from "react"
import Header from "../components/layout/Header"
import DocumentUploader from "../components/Admin/DocumentUploader"
import DocumentList from "../components/Admin/DocumentList"
import ReindexPanel from "../components/Admin/ReindexPanel"
import StatusBanner from "../components/Admin/StatusBanner"

const Admin = () => {
    const [documents, setDocuments] = useState([
        { id: "1", name: "policy.txt", chunks: 24, status: "indexed", updatedAt: "2025-07-12" },
        { id: "2", name: "faq.txt", chunks: 12, status: "indexed", updatedAt: "2025-07-10" },
        { id: "3", name: "guide.txt", chunks: 31, status: "pending", updatedAt: "2025-07-14" },
    ]);
    const [status, setStatus] = useState(null); // { type: 'success' | 'error', message: string }

    const handleUpload = useCallback((files) => {
        const newDocs = files.map((file, i) => ({
            id: `${Date.now()}-${i}`,
            name: file.name,
            chunks: 0,
            status: "pending",
            updatedAt: new Date().toISOString().slice(0, 10),
        }));
        setDocuments((prev) => [...newDocs, ...prev]);
        setStatus({ type: "success", message: `${files.length} document${files.length > 1 ? "s" : ""} uploaded. Re-index to make them searchable.` });
    }, []);

    const handleDelete = useCallback((id) => {
        setDocuments((prev) => prev.filter((doc) => doc.id !== id));
        setStatus({ type: "success", message: "Document removed." });
    }, []);

    const handleReindex = useCallback(() => {
        setDocuments((prev) => prev.map((doc) => ({ ...doc, status: "indexed" })));
        setStatus({ type: "success", message: "Re-indexing complete. All documents are up to date." });
    }, []);

    return (
        <div className="font-sans min-h-screen bg-orange-50/40">
            <Header />
            <main className="max-w-4xl mx-auto px-4 py-8 space-y-6">
                <div>
                    <h1 className="text-2xl font-semibold text-orange-900">Document Admin</h1>
                    <p className="text-sm text-orange-700/70 mt-1">
                        Upload, edit, and re-index the documents used to answer questions.
                    </p>
                </div>

                {status && (
                    <StatusBanner
                        type={status.type}
                        message={status.message}
                        onDismiss={() => setStatus(null)}
                    />
                )}

                <DocumentUploader onUpload={handleUpload} />

                <ReindexPanel documents={documents} onReindex={handleReindex} />

                <DocumentList documents={documents} onDelete={handleDelete} />
            </main>
        </div>
    )
}

export default Admin