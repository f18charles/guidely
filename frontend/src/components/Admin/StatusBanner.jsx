// components/Admin/StatusBanner.jsx
import { MdCheckCircle, MdError, MdClose } from "react-icons/md"

const StatusBanner = ({ type = "success", message, onDismiss }) => {
    const isError = type === "error";

    return (
        <div
            className={`flex items-center justify-between gap-3 rounded-xl px-4 py-3 text-sm ${
                isError
                    ? "bg-red-50 text-red-700 border border-red-200"
                    : "bg-orange-100 text-orange-800 border border-orange-200"
            }`}
        >
            <div className="flex items-center gap-2">
                {isError ? <MdError className="text-lg" /> : <MdCheckCircle className="text-lg" />}
                <span>{message}</span>
            </div>

            <button
                type="button"
                onClick={onDismiss}
                className="text-current opacity-60 hover:opacity-100 transition-opacity"
                aria-label="Dismiss"
            >
                <MdClose className="text-base" />
            </button>
        </div>
    )
}

export default StatusBanner