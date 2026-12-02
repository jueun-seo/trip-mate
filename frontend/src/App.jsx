import { Navigate, Route, Routes } from 'react-router'
import NavBar from './components/NavBar.jsx'
import PlaceDetail from './routes/PlaceDetail.jsx'
import PlaceList from './routes/PlaceList.jsx'
import TripDetail from './routes/TripDetail.jsx'
import TripList from './routes/TripList.jsx'
import Chat from './routes/Chat.jsx'
import Plan from './routes/Plan.jsx'

export default function App() {
  return (
    <>
      <NavBar />
      <Routes>
        <Route path="/" element={<Navigate to="/places" replace />} />
        <Route path="/places" element={<PlaceList />} />
        <Route path="/places/:contentid" element={<PlaceDetail />} />
        <Route path="/trips" element={<TripList />} />
        <Route path="/trips/:id" element={<TripDetail />} />
        <Route path="/chat" element={<Chat/>} />
        <Route path="/plan" element={<Plan/>} />
      </Routes>
    </>
  )
}
