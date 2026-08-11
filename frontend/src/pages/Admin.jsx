// pages/Admin.jsx
import { useState, useCallback, useEffect } from "react"
import Header from "../components/layout/Header"
import DocumentUploader from "../components/Admin/DocumentUploader"
import DocumentList from "../components/Admin/DocumentList"
import ReindexPanel from "../components/Admin/ReindexPanel"
import StatusBanner from "../components/Admin/StatusBanner"
import DocumentEditor from "../components/Admin/DocumentEditor"
import { documents_fetch, documents_upload, document_delete, document_update, document_replace, reindex_all } from "../utils/client"

// documents { id, doc_name, status, chunks, updated_at},

const Admin = () => {
    const [documents, setDocuments] = useState([]);
    const [status, setStatus] = useState(null); // { type: 'success' | 'error', message: string }
    const [editingDocId, setEditingDocId] = useState(null);

    const refreshDocs = useCallback(async () => {
        try {
            const docs = await documents_fetch()
            setDocuments(docs ?? [])
        } catch (err) {
            setStatus({ type: "error", message: "Couldn't load documents. Please refresh." });
        }
    }, []);

    useEffect(() => {
        refreshDocs()
    }, [refreshDocs])

    const editingDoc = documents?.find((d) => d.id === editingDocId) || null;

    const handleUpload = useCallback(async (files) => {
        try {
            for (const file of files) {
                const formData = new FormData();
                formData.append("file", file);
                await documents_upload(formData);
            }
            await refreshDocs();
            setStatus({ type: "success", message: "Documents uploaded successfully." });
        } catch (err) {
            setStatus({ type: "error", message: "Upload failed. Please try again." });
        }
    }, [refreshDocs]);

    const handleDelete = useCallback(async (id) => {
        try {
            await document_delete(id);
            setDocuments((prev) => prev.filter((doc) => doc.id !== id));
            setStatus({ type: "success", message: "Document removed." });
        } catch (err) {
            setStatus({ type: "error", message: "Failed to delete document. Please try again." });
        }
    }, []);

    const handleReindex = useCallback(async () => {
        try {
            const result = await reindex_all();
            await refreshDocs();
            if (result.failed.length > 0) {
                setStatus({
                    type: "error",
                    message: `Re-indexed ${result.reindexed} document(s); ${result.failed.length} failed. Check their status in the list.`,
                });
            } else {
                setStatus({ type: "success", message: `Re-indexing complete. ${result.reindexed} document(s) up to date.` });
            }
        } catch (err) {
            setStatus({ type: "error", message: "Re-indexing failed. Please try again." });
        }
    }, [refreshDocs]);

    // Inline text edit
    const handleSaveText = useCallback(async (id, newContent) => {
        try {
            await document_update(id, newContent);
            await refreshDocs();
            setEditingDocId(null);
            setStatus({ type: "success", message: "Changes saved and re-indexed." });
        } catch (err) {
            setStatus({ type: "error", message: "Failed to save changes. Please try again." });
        }
    }, [refreshDocs]);

    // Full file replace — backend deletes old chunks and re-parses everything.
    // POST /documents/{id}/replace (multipart)
    const handleReplaceFile = useCallback(async (id, file) => {
        try {
            await document_replace(id, file);
            await refreshDocs();
            setEditingDocId(null);
            setStatus({ type: "success", message: "Document replaced and re-indexed." });
        } catch (err) {
            const message = err?.response?.status === 409
                ? `A document named "${file.name}" already exists.`
                : "Failed to replace document. Please try again.";
            setStatus({ type: "error", message });
        }
    }, [refreshDocs]);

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

                <DocumentList
                    documents={documents}
                    onDelete={handleDelete}
                    onEdit={(id) => setEditingDocId(id)}
                />
            </main>

            {editingDoc && (
                <DocumentEditor
                    doc={editingDoc}
                    onSave={handleSaveText}
                    onReplace={handleReplaceFile}
                    onCancel={() => setEditingDocId(null)}
                />
            )}
        </div>
    )
}

export default Admin