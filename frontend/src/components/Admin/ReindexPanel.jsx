// components/Admin/ReindexPanel.jsx
import { useState } from "react"
import { MdRefresh } from "react-icons/md"

const ReindexPanel = ({ documents, onReindex }) => {
    const [isReindexing, setIsReindexing] = useState(false);
    const pendingCount = documents.filter((d) => d.status !== "indexed").length;

    const handleClick = async () => {
        setIsReindexing(true);
        // Simulated delay — replace with actual POST /documents/reindex call
        await new Promise((resolve) => setTimeout(resolve, 900));
        onReindex();
        setIsReindexing(false);
    };

    return (
        <div className="flex items-center justify-between bg-orange-100/60 border border-orange-200 rounded-2xl px-5 py-4">
            <div>
                <p className="text-sm font-medium text-orange-900">
                    {pendingCount > 0
                        ? `${pendingCount} document${pendingCount > 1 ? "s" : ""} awaiting index`
                        : "All documents are indexed"}
                </p>
                <p className="text-xs text-orange-700/60 mt-0.5">
                    Re-indexing skips unchanged files and only embeds new or edited content.
                </p>
            </div>

            <button
                type="button"
                onClick={handleClick}
                disabled={isReindexing || pendingCount === 0}
                className="flex items-center gap-2 px-4 py-2 rounded-full bg-orange-600 text-white text-sm font-medium hover:bg-orange-700 disabled:bg-orange-300 disabled:cursor-not-allowed transition-colors flex-shrink-0"
            >
                <MdRefresh className={isReindexing ? "animate-spin" : ""} />
                {isReindexing ? "Re-indexing..." : "Re-index"}
            </button>
        </div>
    )
}

export default ReindexPanel