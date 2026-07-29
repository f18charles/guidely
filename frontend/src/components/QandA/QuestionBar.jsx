import { useRef } from "react";
import { MdSearch } from "react-icons/md";

const QuestionBar = () => {
//     import React, { useRef } from 'react';

// export default function AutoExpandingTextarea() {
//   

//   return (
//     
//   );
// }
    const questionAreaRef = useRef(null);

    const handleInput = () => {
        const textarea = questionAreaRef.current;
        if (!textarea) return;
 
        textarea.style.height = 'auto';
        const newHeight = Math.min(textarea.scrollHeight, 256);
        
        textarea.style.height = `${newHeight}px`;
    };

    return (
            <form action="" className="w-full">
                <div className="flex border-2 rounded-2xl items-end bg-orange-50 border-orange-700 p-2 w-full">
                    <textarea
                    ref={questionAreaRef}
                    rows="1"
                    onInput={handleInput}
                    className="flex-1 min-w-0 p-2 px-4 mx-1 bg-transparent focus:outline-none overflow-y-auto resize-none h-[40px]"
                    placeholder="Type your question..."
                    />
                    <button type="submit" className="flex-shrink-0 text-white bg-orange-600 p-3 mr-1 rounded-full text-xl h-11 w-11 flex items-center justify-center">
                    <MdSearch />
                    </button>
                </div>                
            </form>
    )
}

export default QuestionBar;