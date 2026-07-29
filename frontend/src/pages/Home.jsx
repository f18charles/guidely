import QuestionBar from "../components/QandA/QuestionBar"

const Home = () => {
    return (
        // min-h-screen makes the page take up 100% of the viewport height
        <div className="flex flex-col min-h-screen bg-orange-50">
            
            {/* 1. Your main page content goes here */}
            <main className="flex-1 p-4 overflow-y-auto">
                <p>Your chat messages, history, or main text go here...</p>
                <p>As this content grows, the question bar will stay pinned below it.</p>
            </main>

            {/* 2. Your Sticky Question Bar */}
            <div className="sticky bottom-0 w-full pt-2 pb-4 z-50">
                <QuestionBar />
            </div>
            
        </div>
    )
}

export default Home
