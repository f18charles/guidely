import AnswerScreen from "../components/QandA/AnswerScreen"
import QuestionBar from "../components/QandA/QuestionBar"

const Home = () => {
    return (
        // min-h-screen makes the page take up 100% of the viewport height
        <div className="flex container flex-col min-h-full">
            <div className="fixed bottom-0 w-[70%]">
                {/* 1. Your main page content goes here */}
                <div className="flex-grow">
                    <AnswerScreen />
                </div>
                

                {/* 2. Your Sticky Question Bar */}
                <div className="sticky bottom-0 w-full pt-2 pb-4 z-50">
                    <QuestionBar />
                </div>
            </div>
        </div>
    )
}

export default Home
