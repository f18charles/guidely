import { Routes, Route } from "react-router-dom"
import Layout from "./components/layout/Layout"
import Home from "./pages/Home"
import Admin from "./pages/Admin"
import AnswerScreen from "./components/QandA/AnswerScreen"

function App() {
  

  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<Home />} />
      </Route>
      <Route path={`conversations/{conversation_id}`} element={<AnswerScreen conversation_id={`conversation_id`}/>} />
      <Route path="admin" element={<Admin />} />
    </Routes>
  )
}

export default App
