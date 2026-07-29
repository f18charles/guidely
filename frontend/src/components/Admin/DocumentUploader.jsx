// components/Admin/DocumentUploader.jsx
import { useRef, useState } from "react"
import { MdUploadFile } from "react-icons/md"

const DocumentUploader = ({ onUpload }) => {
    const inputRef = useRef(null);
    const [isDragging, setIsDragging] = useState(false);

    const processFiles = (fileList) => {
        const files = Array.from(fileList || []);
        if (files.length === 0) return;
        onUpload(files);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        setIsDragging(false);
        processFiles(e.dataTransfer.files);
    };

    return (
        <div
            onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={handleDrop}
            className={`border-2 border-dashed rounded-2xl p-8 text-center transition-colors ${
                isDragging ? "border-orange-600 bg-orange-100" : "border-orange-300 bg-white"
            }`}
        >
            <MdUploadFile className="mx-auto text-4xl text-orange-500 mb-2" />
            <p className="text-orange-900 font-medium">Drag & drop documents here</p>
            <p className="text-sm text-orange-700/60 mt-1">or</p>

            <button
                type="button"
                onClick={() => inputRef.current?.click()}
                className="mt-3 inline-flex items-center px-4 py-2 rounded-full bg-orange-600 text-white text-sm font-medium hover:bg-orange-700 transition-colors"
            >
                Browse files
            </button>

            <input
                ref={inputRef}
                type="file"
                multiple
                className="hidden"
                onChange={(e) => {
                    processFiles(e.target.files);
                    e.target.value = "";
                }}
            />

            <p className="text-xs text-orange-700/50 mt-3">
                Supported: .txt, .md, .pdf, .docx
            </p>
        </div>
    )
}

export default DocumentUploader