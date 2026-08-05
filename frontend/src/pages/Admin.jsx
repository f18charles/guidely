// pages/Admin.jsx
import { useState, useCallback, useEffect } from "react"
import Header from "../components/layout/Header"
import DocumentUploader from "../components/Admin/DocumentUploader"
import DocumentList from "../components/Admin/DocumentList"
import ReindexPanel from "../components/Admin/ReindexPanel"
import StatusBanner from "../components/Admin/StatusBanner"
import DocumentEditor from "../components/Admin/DocumentEditor"

// documents { id, name, status, chunks, updated_at},

const Admin = () => {
    const [documents, setDocuments] = useState([]);
    const [status, setStatus] = useState(null); // { type: 'success' | 'error', message: string }
    const [editingDocId, setEditingDocId] = useState(null);

    useEffect(()=>{
        async function fetchDocs(){
            const res = await fetch("http://localhost:8000/documents")
            if (res.ok){
                const docs = await res.body
                console.log(res)
                setDocuments(docs)
            }
        }
        fetchDocs()
    }, [])

    useEffect(()=>{
        console.log("without []")
    })

    useEffect(()=>{
        console.log("with [document]")
        console.log(document)
    },[document])

    const editingDoc = documents.find((d) => d.id === editingDocId) || null;

    

    const handleUpload = useCallback((files) => {
        const newDocs = files.map((file, i) => ({
            id: `${Date.now()}-${i}`,
            name: file.name,
            chunks: 0,
            status: "pending",
            updatedAt: new Date().toISOString().slice(0, 10),
            content: "", // populated once backend parses the file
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

    // Inline text edit — backend diffs against previous content and only
    // re-embeds chunks that actually changed. PATCH /documents/{id}
    const handleSaveText = useCallback(async (id, newContent) => {
        setEditingDocId(null);
        setDocuments((prev) =>
            prev.map((doc) =>
                doc.id === id
                    ? { ...doc, content: newContent, status: "pending", updatedAt: new Date().toISOString().slice(0, 10) }
                    : doc
            )
        );

        try {
            // await fetch(`/api/documents/${id}`, {
            //     method: "PATCH",
            //     headers: { "Content-Type": "application/json" },
            //     body: JSON.stringify({ content: newContent }),
            // });
            setStatus({ type: "success", message: "Changes saved. Re-index to update the affected chunks." });
        } catch (err) {
            setStatus({ type: "error", message: "Failed to save changes. Please try again." });
        }
    }, []);

    // Full file replace — backend deletes old chunks and re-parses everything.
    // POST /documents/{id}/replace (multipart)
    const handleReplaceFile = useCallback(async (id, file) => {
        setEditingDocId(null);
        setDocuments((prev) =>
            prev.map((doc) =>
                doc.id === id
                    ? { ...doc, name: file.name, chunks: 0, status: "pending", updatedAt: new Date().toISOString().slice(0, 10) }
                    : doc
            )
        );

        try {
            // const formData = new FormData();
            // formData.append("file", file);
            // await fetch(`/api/documents/${id}/replace`, { method: "POST", body: formData });
            setStatus({ type: "success", message: "Document replaced. Re-index to rebuild its embeddings." });
        } catch (err) {
            setStatus({ type: "error", message: "Failed to replace document. Please try again." });
        }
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