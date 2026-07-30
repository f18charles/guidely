import AnswerScreen from "../components/QandA/AnswerScreen"
import QuestionBar from "../components/QandA/QuestionBar"

const Home = () => {
    return (
        <div className="flex flex-col h-full min-h-0">
            <div className="flex-1 min-h-0 overflow-y-auto scrollbar-thin scrollbar-track-none scrollbar-thumb-gray-300 hover:scrollbar-thumb-gray-300">
                <AnswerScreen />
            </div>

            <div className="shrink-0 pt2 bt-1 bg-orange-100">
                <QuestionBar />
            </div>
        </div>
    )
}

export default Home
