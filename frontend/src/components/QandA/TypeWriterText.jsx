import { useEffect, useRef, useState } from "react";

const TypeWriterText = ({ text, animate = false, onDone }) => {
    const [visibleCount, setVisibleCount] = useState(animate ? 0 : text.length)
    const finishedRef = useRef(!animate)

    useEffect(() => {
        if (!animate || finishedRef.current) return

        const interval = setInterval(() => {
            setVisibleCount((prev) => {
                const next = Math.min(prev + 2, text.length)
                if (next >= text.length) {
                    clearInterval(interval)
                    finishedRef.current = true
                    onDone?.()
                }
                return next
            })
        }, 12)
        return () => clearInterval(interval)
    }, [])

    const skipToEnd = () => {
        if (finishedRef.current) return
        finishedRef.current = true
        setVisibleCount(text.length)
        onDone?.()
    }

    const isTyping = visibleCount < text.length

    return (
        <span onClick={isTyping ? skipToEnd : undefined} className={isTyping ? "cursor-pointer" : ""}>
            {text.slice(0, visibleCount)}
            {isTyping && (
                <span className="inline-block w-1.5 h-4 bg-orange-500 ml-0.5 align-middle animate-pulse"/>
            )}
        </span>
    )
}

export default TypeWriterText;