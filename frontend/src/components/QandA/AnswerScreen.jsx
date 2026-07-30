const AnswerScreen = () => {

    const mock = [
        {"id": 0, "type": "user", "content":"hello could you give me the procurement guidelines", "sources":null},
        {"id": 1, "type": "response", "content":"Hi, these are some of the guidelines \n 1. Get a copy of form 32B \n 2. Fill in the relevant details. \n 3. Submit via the portal at https://submission.procurement.service.com", "sources":[{"id":0, "doc":"Procurement doc", "link":"https://file1.com"},{"id":1,"doc":"Filling guidelines", "link":"https://file2.com"}]},
        {"id": 2, "type": "user", "content":"hello could you give me the procurement guidelines. hello could you give me the procurement guidelines, hello could you give me the procurement guidelines", "sources":null},
        {"id": 3, "type": "response", "content":"Hi, these are some of the guidelines \n 1. Get a copy of form 32B \n 2. Fill in the relevant details. \n 3. Submit via the portal at https://submission.procurement.service.com", "sources":[{"id":0, "doc":"Procurement doc", "link":"https://file1.com"},{"id":1,"doc":"Filling guidelines", "link":"https://file2.com"}]},
        {"id": 4, "type": "user", "content":"hello could you give me the procurement guidelines", "sources":null},
        {"id": 5, "type": "response", "content":"Hi, these are some of the guidelines \n 1. Get a copy of form 32B \n 2. Fill in the relevant details. \n 3. Submit via the portal at https://submission.procurement.service.com", "sources":[{"id":0, "doc":"Procurement doc", "link":"https://file1.com"},{"id":1,"doc":"Filling guidelines", "link":"https://file2.com"}]},
        {"id": 6, "type": "user", "content":"hello could you give me the procurement guidelines", "sources":null},
        {"id": 7, "type": "response", "content":"Hi, these are some of the guidelines \n 1. Get a copy of form 32B \n 2. Fill in the relevant details. \n 3. Submit via the portal at https://submission.procurement.service.com", "sources":[{"id":0, "doc":"Procurement doc", "link":"https://file1.com"},{"id":1,"doc":"Filling guidelines", "link":"https://file2.com"}]},
        {"id": 8, "type": "user", "content":"hello could you give me the procurement guidelines", "sources":null},
        {"id": 9, "type": "response", "content":"Hi, these are some of the guidelines \n 1. Get a copy of form 32B \n 2. Fill in the relevant details. \n 3. Submit via the portal at https://submission.procurement.service.com", "sources":[{"id":0, "doc":"Procurement doc", "link":"https://file1.com"},{"id":1,"doc":"Filling guidelines", "link":"https://file2.com"}]},
        {"id": 10, "type": "user", "content":"hello could you give me the procurement guidelines", "sources":null},
        {"id": 11, "type": "response", "content":"Hi, these are some of the guidelines \n 1. Get a copy of form 32B \n 2. Fill in the relevant details. \n 3. Submit via the portal at https://submission.procurement.service.com", "sources":[{"id":0, "doc":"Procurement doc", "link":"https://file1.com"},{"id":1,"doc":"Filling guidelines", "link":"https://file2.com"}]},
    ]

    return (
        <div className="flex flex-col">
            {
                mock.map((chat) => {
                    const classes = chat.type === "user" 
                    ? "bg-orange-200 self-end" 
                    : "bg-gray-50 self-start flex-1"

                    return (
                        <div key={chat.id} className={`flex-1 p-2 mt-1 mb-2 max-w-[65%] rounded-xl shadow-sm ${classes}`}>
                            <p className="whitespace-pre-line">{chat.content}</p>
                            <div className="mt-3 flex flex-wrap gap-1.5">
                                {chat.sources?.map((i) => {
                                    return (
                                        <p key={i.id} className="bg-gray-200 p-1 mt-1 text-gray-500 text-xs hover:text-orange-500 hover:cursor-pointer">
                                            🔗 <a href={i.link}>{i.doc}</a>
                                        </p>
                                    )
                                })}
                            </div>
                        </div>
                    )    
                })
            }
        </div>
    )
}

export default AnswerScreen;