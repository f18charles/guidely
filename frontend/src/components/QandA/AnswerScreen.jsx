import TypeWriterText from "./TypeWriterText"

const AnswerScreen = ({conversation_id, messages, isSending, onAnswerRevealed}) => {
    if (messages.length === 0 && !isSending) {
        return (
            <div className="flex items-center justify-center h-full text-orange-700/50 text-sm px-4 text-center">
                Ask a question. Any question.
            </div>
        )
    }
    

    return (
        <div className="flex flex-col p-3">
            {
                messages.map((chat) => {
                    const isUser = chat.role === "user"
                    const classes = isUser 
                    ? "bg-orange-200 self-end" 
                    : chat.isError
                        ? "bg-red-50 border border-red-200 text-red-800 self-start flex-1"
                        :"bg-gray-50 self-start flex-1"

                    const shouldAnimate = !isUser && !chat.isError && chat.justArrived

                    return (
                        <div key={chat.id} className={`flex-1 p-2 mt-1 mb-2 max-w-[65%] rounded-xl shadow-sm ${classes}`}>
                            <p className="whitespace-pre-line">
                                {shouldAnimate ? (
                                    <TypeWriterText 
                                        text={chat.content}
                                        animate
                                        onDone={() => onAnswerRevealed?.(chat.id)}
                                    />
                                ) : (
                                    chat.content
                                )}
                            </p>
                            {chat.sources?.length > 0 && (
                                <div className="mt-3 flex flex-wrap gap-1.5">
                                    {chat.sources?.map((source, i) => (
                                        <span
                                            key={i}
                                            title={source.snippet || undefined}
                                            className="bg-gray-200 p-1 mt-1 text-gray-500 text-xs"
                                        >
                                            {source.doc_name}
                                        </span>
                                    ))}
                                </div>
                            )}
                        </div>
                    )    
                })
            }
            {isSending && (
                <div className="flex-1 p-2 mt-1 mb-2 max-w-[65%] rounded-xl shadow-sm bg-gray-50 self-start">
                    <p className="text-orange-700/50 text-sm animate-pulse">Thinking...</p>
                </div>
            )}
        </div>
    )
}

export default AnswerScreen;