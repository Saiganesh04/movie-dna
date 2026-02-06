import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Layout from './components/layout/Layout'
import HomePage from './pages/HomePage'
import GalaxyPage from './pages/GalaxyPage'
import MoviePage from './pages/MoviePage'
import MoodPage from './pages/MoodPage'
import BlendPage from './pages/BlendPage'
import DirectorsPage from './pages/DirectorsPage'
import DiscoverPage from './pages/DiscoverPage'
import AboutPage from './pages/AboutPage'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<HomePage />} />
          <Route path="galaxy" element={<GalaxyPage />} />
          <Route path="movie/:id" element={<MoviePage />} />
          <Route path="mood" element={<MoodPage />} />
          <Route path="blend" element={<BlendPage />} />
          <Route path="directors" element={<DirectorsPage />} />
          <Route path="discover" element={<DiscoverPage />} />
          <Route path="about" element={<AboutPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
