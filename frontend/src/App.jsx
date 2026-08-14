import { Routes, Route } from "react-router-dom"
import Layout from "./components/layout/Layout"
import Home from "./pages/Home"
import Admin from "./pages/Admin"

function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<Home />} />
        <Route path="conversations/:conversationId" element={<Home />} />
        <Route path="admin" element={<Admin />} />
      </Route>
    </Routes>
  )
}

export default App