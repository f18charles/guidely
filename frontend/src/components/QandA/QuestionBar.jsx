import { useRef, useState } from "react";
import { MdSearch } from "react-icons/md";

const QuestionBar = ({onAsk, disabled}) => {
    const questionAreaRef = useRef(null);
    const [value, setValue] = useState("")

    const resizeTextarea = () => {
        const textarea = questionAreaRef.current
        if (!textarea) return

        textarea.style.height = 'auto'
        const newHeight = Math.min(textarea.scrollHeight, 256)

        textarea.style.height = `${newHeight}px`
    }

    const handleChange = (e) => {
        setValue(e.target.value)
        resizeTextarea()
    }

    const submit = () => {
        const trimmed = value.trim()
        if (!trimmed || disabled) return

        onAsk(trimmed)
        setValue("")
        if (questionAreaRef.current) {
            questionAreaRef.current.style.height = '40px'
        }
    }

    const handleSubmit = (e) => {
        e.preventDefault()
        submit()
    };

    const handleKeyDown = (e) => {
        if (e.key === "Enter" && e.ctrlKey) {
            e.preventDefault()
            submit()
        }
    }

    return (
        <div className="w-full bg-orange-100 pb-5 pt-3">
            <form onSubmit={handleSubmit} className="w-full">
                <div className="flex border-2 rounded-2xl items-end bg-orange-50 border-orange-700 p-2 w-full">
                    <textarea
                    ref={questionAreaRef}
                    rows="1"
                    value={value}
                    onChange={handleChange}
                    onKeyDown={handleKeyDown}
                    disabled={disabled}
                    className="flex-1 min-w-0 p-2 px-4 mx-1 bg-transparent focus:outline-none overflow-y-auto resize-none h-[40px] disabled:opacity-60"
                    placeholder="Type your question..."
                    />
                    <button
                        type="submit"
                        disabled={disabled || !value.trim()}
                        className="flex-shrink-0 text-white bg-orange-600 p-3 mr-1 rounded-full text-xl h-11 w-11 flex items-center justify-center disabled:bg-orange-300 disabled:cursor-not-allowed transition-colors hover:cursor-pointer"
                    >
                    <MdSearch />
                    </button>
                </div>                
            </form>
        </div>
    )
}

export default QuestionBar;