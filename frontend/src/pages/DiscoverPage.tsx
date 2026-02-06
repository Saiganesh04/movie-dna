import { useState } from 'react'
import { motion } from 'framer-motion'
import { Filter, X } from 'lucide-react'
import { useMovies, useAvailableFilters } from '../api/movies'
import MovieGrid from '../components/movies/MovieGrid'
import Button from '../components/ui/Button'
import Badge from '../components/ui/Badge'

export default function DiscoverPage() {
  const [showFilters, setShowFilters] = useState(false)
  const [selectedGenre, setSelectedGenre] = useState<string | null>(null)
  const [selectedDecade, setSelectedDecade] = useState<string | null>(null)
  const [page, setPage] = useState(1)

  const { data: filters } = useAvailableFilters()
  const { data: movies, isLoading } = useMovies({
    page,
    page_size: 20,
    genre: selectedGenre || undefined,
    decade: selectedDecade || undefined,
    sort_by: 'popularity',
    sort_order: 'desc',
  })

  const clearFilters = () => {
    setSelectedGenre(null)
    setSelectedDecade(null)
    setPage(1)
  }

  const hasFilters = selectedGenre || selectedDecade

  return (
    <div className="min-h-screen pt-24 pb-16 px-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-black font-heading mb-2">Discover</h1>
            <p className="text-text-secondary">Browse and filter all movies</p>
          </div>
          <Button
            variant="secondary"
            onClick={() => setShowFilters(!showFilters)}
          >
            <Filter className="w-4 h-4 mr-2" />
            Filters
            {hasFilters && (
              <span className="ml-2 px-1.5 py-0.5 bg-primary/20 text-primary text-xs rounded">
                Active
              </span>
            )}
          </Button>
        </div>

        {/* Filters */}
        {showFilters && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="mb-8 p-6 bg-surface rounded-card border border-border"
          >
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-semibold">Filters</h3>
              {hasFilters && (
                <button
                  onClick={clearFilters}
                  className="text-sm text-text-secondary hover:text-primary transition-colors"
                >
                  Clear all
                </button>
              )}
            </div>

            {/* Genres */}
            <div className="mb-6">
              <h4 className="text-sm text-text-secondary mb-3">Genre</h4>
              <div className="flex flex-wrap gap-2">
                {filters?.genres.map((genre) => (
                  <button
                    key={genre}
                    onClick={() =>
                      setSelectedGenre(selectedGenre === genre ? null : genre)
                    }
                    className={`px-3 py-1.5 rounded-badge text-sm transition-colors ${
                      selectedGenre === genre
                        ? 'bg-primary text-white'
                        : 'bg-surface-light text-text-secondary hover:text-text-primary'
                    }`}
                  >
                    {genre}
                  </button>
                ))}
              </div>
            </div>

            {/* Decades */}
            <div>
              <h4 className="text-sm text-text-secondary mb-3">Decade</h4>
              <div className="flex flex-wrap gap-2">
                {filters?.decades.map((decade) => (
                  <button
                    key={decade}
                    onClick={() =>
                      setSelectedDecade(selectedDecade === decade ? null : decade)
                    }
                    className={`px-3 py-1.5 rounded-badge text-sm transition-colors ${
                      selectedDecade === decade
                        ? 'bg-primary text-white'
                        : 'bg-surface-light text-text-secondary hover:text-text-primary'
                    }`}
                  >
                    {decade}
                  </button>
                ))}
              </div>
            </div>
          </motion.div>
        )}

        {/* Active filters display */}
        {hasFilters && (
          <div className="flex items-center gap-2 mb-6">
            <span className="text-sm text-text-secondary">Showing:</span>
            {selectedGenre && (
              <Badge className="flex items-center gap-1">
                {selectedGenre}
                <button onClick={() => setSelectedGenre(null)}>
                  <X className="w-3 h-3" />
                </button>
              </Badge>
            )}
            {selectedDecade && (
              <Badge className="flex items-center gap-1">
                {selectedDecade}
                <button onClick={() => setSelectedDecade(null)}>
                  <X className="w-3 h-3" />
                </button>
              </Badge>
            )}
          </div>
        )}

        {/* Movies grid */}
        <MovieGrid
          movies={movies?.items}
          isLoading={isLoading}
          emptyMessage="No movies match your filters"
        />

        {/* Pagination */}
        {movies && movies.total_pages > 1 && (
          <div className="flex items-center justify-center gap-2 mt-12">
            <Button
              variant="secondary"
              size="sm"
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              disabled={page === 1}
            >
              Previous
            </Button>
            <span className="px-4 text-text-secondary">
              Page {page} of {movies.total_pages}
            </span>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => setPage((p) => p + 1)}
              disabled={page >= movies.total_pages}
            >
              Next
            </Button>
          </div>
        )}
      </div>
    </div>
  )
}
