// components/Admin/DocumentEditor.jsx
import { useState, useRef } from "react"
import { MdClose, MdUploadFile, MdEdit } from "react-icons/md"

const DocumentEditor = ({ doc, onSave, onReplace, onCancel }) => {
    const [mode, setMode] = useState("text"); // "text" | "replace"
    const [content, setContent] = useState(doc.content || "");
    const [replacementFile, setReplacementFile] = useState(null);
    const inputRef = useRef(null);

    const hasTextChanges = content !== (doc.content || "");

    const handleSave = () => {
        if (mode === "text" && hasTextChanges) {
            onSave(doc.id, content); // diff + re-embed changed chunks only
        } else if (mode === "replace" && replacementFile) {
            onReplace(doc.id, replacementFile); // full re-parse + re-embed
        } else {
            onCancel();
        }
    };

    const canEditInline = doc.doc_name.match(/\.(txt|md)$/i);

    return (
        <div className="fixed inset-0 bg-orange-950/30 flex items-center justify-center p-4 z-50 font-sans">
            <div className="bg-white rounded-2xl w-full max-w-2xl max-h-[85vh] flex flex-col overflow-hidden">

                {/* Header */}
                <div className="flex items-center justify-between px-5 py-4 border-b border-orange-100">
                    <div>
                        <h2 className="text-sm font-semibold text-orange-900">Edit {doc.doc_name}</h2>
                        <p className="text-xs text-orange-700/60 mt-0.5">
                            {mode === "text"
                                ? "Only changed sections will be re-embedded."
                                : "The full document will be re-parsed and re-indexed."}
                        </p>
                    </div>
                    <button onClick={onCancel} className="text-orange-500 hover:text-orange-800">
                        <MdClose className="text-xl" />
                    </button>
                </div>

                {/* Mode toggle */}
                <div className="flex gap-1 px-5 pt-3">
                    {canEditInline && (
                        <button
                            type="button"
                            onClick={() => setMode("text")}
                            className={`flex items-center gap-1.5 text-sm px-3 py-1.5 rounded-full transition-colors ${
                                mode === "text" ? "bg-orange-600 text-white" : "bg-orange-50 text-orange-700 hover:bg-orange-100"
                            }`}
                        >
                            <MdEdit className="text-base" /> Edit text
                        </button>
                    )}
                    <button
                        type="button"
                        onClick={() => setMode("replace")}
                        className={`flex items-center gap-1.5 text-sm px-3 py-1.5 rounded-full transition-colors ${
                            mode === "replace" ? "bg-orange-600 text-white" : "bg-orange-50 text-orange-700 hover:bg-orange-100"
                        }`}
                    >
                        <MdUploadFile className="text-base" /> Replace file
                    </button>
                </div>

                {/* Body */}
                <div className="flex-1 overflow-y-auto px-5 py-4">
                    {mode === "text" ? (
                        <textarea
                            value={content}
                            onChange={(e) => setContent(e.target.value)}
                            className="w-full h-72 resize-none rounded-xl border border-orange-200 p-3 text-sm text-orange-950 focus:outline-none focus:ring-2 focus:ring-orange-400"
                            placeholder="Document text..."
                        />
                    ) : (
                        <div
                            onClick={() => inputRef.current?.click()}
                            className="border-2 border-dashed border-orange-300 rounded-xl p-8 text-center cursor-pointer hover:bg-orange-50 transition-colors"
                        >
                            <MdUploadFile className="mx-auto text-3xl text-orange-500 mb-2" />
                            <p className="text-sm text-orange-900">
                                {replacementFile ? replacementFile.name : "Click to choose a replacement file"}
                            </p>
                            <input
                                ref={inputRef}
                                type="file"
                                className="hidden"
                                onChange={(e) => setReplacementFile(e.target.files?.[0] || null)}
                            />
                        </div>
                    )}
                </div>

                {/* Footer */}
                <div className="flex justify-end gap-2 px-5 py-4 border-t border-orange-100">
                    <button
                        onClick={onCancel}
                        className="px-4 py-2 rounded-full text-sm font-medium text-orange-700 hover:bg-orange-50 transition-colors"
                    >
                        Cancel
                    </button>
                    <button
                        onClick={handleSave}
                        disabled={mode === "text" ? !hasTextChanges : !replacementFile}
                        className="px-4 py-2 rounded-full text-sm font-medium bg-orange-600 text-white hover:bg-orange-700 disabled:bg-orange-300 disabled:cursor-not-allowed transition-colors"
                    >
                        Save & re-index
                    </button>
                </div>
            </div>
        </div>
    )
}

export default DocumentEditor