// components/Admin/DocumentList.jsx
import { MdDeleteOutline, MdEdit, MdCheckCircle, MdSchedule } from "react-icons/md"

const StatusPill = ({ status }) => {
    const isIndexed = status === "indexed";
    return (
        <span
            className={`inline-flex items-center gap-1 text-xs font-medium px-2.5 py-1 rounded-full ${
                isIndexed
                    ? "bg-green-100 text-green-700"
                    : "bg-orange-100 text-orange-700"
            }`}
        >
            {isIndexed ? <MdCheckCircle className="text-sm" /> : <MdSchedule className="text-sm" />}
            {isIndexed ? "Indexed" : "Pending"}
        </span>
    )
}

const DocumentList = ({ documents, onDelete, onEdit }) => {
    if (documents.length === 0) {
        return (
            <div className="bg-white border border-orange-200 rounded-2xl p-8 text-center text-orange-700/60 text-sm">
                No documents yet. Upload some to get started.
            </div>
        )
    }

    function format_date(date = new Date(), separator = '-') {
        date = new Date(date)
        const day = String(date.getDate()).padStart(2, '0');
        const month = String(date.getMonth() + 1).padStart(2, '0'); // Months are 0-indexed
        const year = date.getFullYear();

        return `${day}${separator}${month}${separator}${year}`;
    }

    return (
        <div className="bg-white border border-orange-200 rounded-2xl overflow-hidden">
            <div className="px-5 py-3 border-b border-orange-100 bg-orange-50">
                <h2 className="text-sm font-semibold text-orange-900">
                    Documents ({documents.length})
                </h2>
            </div>

            <ul className="divide-y divide-orange-100">
                {documents.map((doc) => (
                    <li key={doc.id} className="flex items-center justify-between px-5 py-3 hover:bg-orange-50/60 transition-colors">
                        <div className="min-w-0">
                            <p className="text-sm font-medium text-orange-950 truncate">{doc.doc_name}</p>
                            <p className="text-xs text-orange-700/60 mt-0.5">
                                {doc.chunks} chunks · updated {format_date(doc.updated_at, "-")}
                            </p>
                        </div>

                        <div className="flex items-center gap-3 flex-shrink-0 ml-4">
                            <StatusPill status={doc.status} />

                            <button
                                type="button"
                                onClick={() => onEdit?.(doc.id)}
                                className="text-orange-600 hover:text-orange-800 transition-colors"
                                aria-label={`Edit ${doc.doc_name}`}
                            >
                                <MdEdit className="text-lg" />
                            </button>

                            <button
                                type="button"
                                onClick={() => onDelete?.(doc.id)}
                                className="text-orange-500 hover:text-red-600 transition-colors"
                                aria-label={`Delete ${doc.doc_name}`}
                            >
                                <MdDeleteOutline className="text-lg" />
                            </button>
                        </div>
                    </li>
                ))}
            </ul>
        </div>
    )
}

export default DocumentList