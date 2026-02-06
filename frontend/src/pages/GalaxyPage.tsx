import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { X, Star, Filter, Eye, EyeOff, ExternalLink } from 'lucide-react'
import { useGalaxy } from '../api/galaxy'
import { useGalaxyStore } from '../stores/galaxyStore'
import GalaxyCanvas from '../components/galaxy/GalaxyCanvas'
import { PageLoader } from '../components/ui/LoadingSpinner'
import Button from '../components/ui/Button'
import Badge from '../components/ui/Badge'
import type { GalaxyPoint } from '../types'
import { GENRE_COLORS } from '../utils/colors'

export default function GalaxyPage() {
  const [dimensions, setDimensions] = useState({ width: 0, height: 0 })
  const [showFilters, setShowFilters] = useState(false)
  const {
    filters,
    setFilters,
    clearFilters,
    selectedNode,
    setSelectedNode,
    hoveredNode,
    showEdges,
    setShowEdges,
    hiddenGenres,
    toggleGenre,
    showAllGenres,
    edgeThreshold,
  } = useGalaxyStore()

  const { data: galaxy, isLoading } = useGalaxy(filters, edgeThreshold)

  // Update dimensions on resize
  useEffect(() => {
    const updateDimensions = () => {
      setDimensions({
        width: window.innerWidth,
        height: window.innerHeight - 64, // Subtract navbar height
      })
    }

    updateDimensions()
    window.addEventListener('resize', updateDimensions)
    return () => window.removeEventListener('resize', updateDimensions)
  }, [])

  if (isLoading || dimensions.width === 0) {
    return <PageLoader />
  }

  return (
    <div className="relative w-full h-screen overflow-hidden pt-16">
      {/* Galaxy Canvas */}
      {galaxy && (
        <GalaxyCanvas
          nodes={galaxy.nodes}
          edges={galaxy.edges}
          width={dimensions.width}
          height={dimensions.height}
          onNodeClick={setSelectedNode}
        />
      )}

      {/* Controls overlay */}
      <div className="absolute top-20 left-4 z-10 space-y-2">
        <Button
          variant="secondary"
          size="sm"
          onClick={() => setShowFilters(!showFilters)}
        >
          <Filter className="w-4 h-4 mr-2" />
          Filters
        </Button>

        <Button
          variant="secondary"
          size="sm"
          onClick={() => setShowEdges(!showEdges)}
        >
          {showEdges ? (
            <Eye className="w-4 h-4 mr-2" />
          ) : (
            <EyeOff className="w-4 h-4 mr-2" />
          )}
          Connections
        </Button>
      </div>

      {/* Filter Panel */}
      <AnimatePresence>
        {showFilters && (
          <motion.div
            initial={{ opacity: 0, x: -300 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -300 }}
            className="absolute top-20 left-4 w-72 bg-surface/95 backdrop-blur-sm border border-border rounded-card p-4 z-20"
          >
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-semibold">Filters</h3>
              <button
                onClick={() => setShowFilters(false)}
                className="p-1 hover:bg-surface-light rounded"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {/* Genre toggles */}
            <div className="mb-4">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm text-text-secondary">Genres</span>
                <button
                  onClick={showAllGenres}
                  className="text-xs text-primary hover:underline"
                >
                  Show all
                </button>
              </div>
              <div className="flex flex-wrap gap-2">
                {galaxy?.available_genres.map((genre) => (
                  <button
                    key={genre}
                    onClick={() => toggleGenre(genre)}
                    className={`px-2 py-1 text-xs rounded-badge border transition-colors ${
                      hiddenGenres.has(genre)
                        ? 'border-border text-text-muted opacity-50'
                        : 'border-transparent'
                    }`}
                    style={{
                      backgroundColor: hiddenGenres.has(genre)
                        ? 'transparent'
                        : `${GENRE_COLORS[genre]}20`,
                      color: hiddenGenres.has(genre)
                        ? undefined
                        : GENRE_COLORS[genre],
                    }}
                  >
                    {genre}
                  </button>
                ))}
              </div>
            </div>

            {/* Search */}
            <div className="mb-4">
              <input
                type="text"
                placeholder="Search movies..."
                value={filters.search || ''}
                onChange={(e) => setFilters({ search: e.target.value || undefined })}
                className="w-full px-3 py-2 bg-surface-light border border-border rounded-button text-sm focus:outline-none focus:border-primary"
              />
            </div>

            <button
              onClick={clearFilters}
              className="text-sm text-text-secondary hover:text-primary transition-colors"
            >
              Clear all filters
            </button>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Legend */}
      <div className="absolute bottom-4 left-4 bg-surface/90 backdrop-blur-sm border border-border rounded-card p-3 z-10 max-w-xs">
        <div className="text-xs text-text-secondary mb-2">Genre Colors</div>
        <div className="flex flex-wrap gap-2">
          {Object.entries(GENRE_COLORS)
            .slice(0, 8)
            .map(([genre, color]) => (
              <div key={genre} className="flex items-center gap-1">
                <div
                  className="w-2 h-2 rounded-full"
                  style={{ backgroundColor: color }}
                />
                <span className="text-xs text-text-muted">{genre}</span>
              </div>
            ))}
        </div>
      </div>

      {/* Stats */}
      <div className="absolute bottom-4 right-4 bg-surface/90 backdrop-blur-sm border border-border rounded-card px-3 py-2 z-10">
        <span className="text-sm text-text-secondary">
          {galaxy?.filtered_movies || 0} / {galaxy?.total_movies || 0} movies
        </span>
      </div>

      {/* Hovered node tooltip */}
      <AnimatePresence>
        {hoveredNode && !selectedNode && (
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.9 }}
            className="fixed bg-surface/95 backdrop-blur-sm border border-border rounded-card p-3 z-30 pointer-events-none"
            style={{
              left: hoveredNode.x + 20,
              top: hoveredNode.y + 64 + 20,
            }}
          >
            <div className="font-medium">{hoveredNode.title}</div>
            <div className="flex items-center gap-2 text-sm text-text-secondary">
              {hoveredNode.year && <span>{hoveredNode.year}</span>}
              {hoveredNode.rating && (
                <>
                  <span>•</span>
                  <div className="flex items-center gap-1">
                    <Star className="w-3 h-3 fill-amber text-amber" />
                    {hoveredNode.rating.toFixed(1)}
                  </div>
                </>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Selected node panel */}
      <AnimatePresence>
        {selectedNode && (
          <motion.div
            initial={{ opacity: 0, x: 300 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 300 }}
            className="absolute top-20 right-4 w-80 bg-surface/95 backdrop-blur-sm border border-border rounded-card overflow-hidden z-20"
          >
            {/* Header */}
            <div className="relative h-32 bg-gradient-to-b from-primary/20 to-transparent">
              <button
                onClick={() => setSelectedNode(null)}
                className="absolute top-2 right-2 p-1 bg-black/40 hover:bg-black/60 rounded-full transition-colors"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {/* Content */}
            <div className="p-4 -mt-16 relative">
              {selectedNode.poster_path && (
                <img
                  src={`https://image.tmdb.org/t/p/w200${selectedNode.poster_path}`}
                  alt={selectedNode.title}
                  className="w-20 h-28 object-cover rounded-card border-2 border-surface mb-3"
                />
              )}

              <h3 className="font-semibold text-lg mb-1">{selectedNode.title}</h3>

              <div className="flex items-center gap-2 mb-3">
                {selectedNode.year && (
                  <span className="text-sm text-text-secondary">
                    {selectedNode.year}
                  </span>
                )}
                {selectedNode.rating && (
                  <>
                    <span className="text-text-muted">•</span>
                    <div className="flex items-center gap-1">
                      <Star className="w-4 h-4 fill-amber text-amber" />
                      <span className="font-mono text-amber">
                        {selectedNode.rating.toFixed(1)}
                      </span>
                    </div>
                  </>
                )}
              </div>

              {/* Genres */}
              <div className="flex flex-wrap gap-1 mb-4">
                {selectedNode.genres.map((genre) => (
                  <Badge key={genre} size="sm">
                    {genre}
                  </Badge>
                ))}
              </div>

              <Link to={`/movie/${selectedNode.id}`}>
                <Button className="w-full">
                  View DNA Profile
                  <ExternalLink className="w-4 h-4 ml-2" />
                </Button>
              </Link>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
