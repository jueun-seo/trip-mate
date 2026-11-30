import { Route, Routes } from 'react-router'
import Home from './routes/Home.jsx'
import PlaceDetail from './routes/PlaceDetail.jsx'
import PlaceList from './routes/PlaceList.jsx'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/places" element={<PlaceList />} />
      <Route path="/places/:contentid" element={<PlaceDetail />} />
    </Routes>
  )
}
