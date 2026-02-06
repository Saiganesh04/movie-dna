import { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Search, X, Film } from 'lucide-react'
import { useMovieSuggestions } from '../../api/movies'
import { useDebounce } from '../../hooks/useDebounce'

interface MovieSearchProps {
  onClose: () => void
  onSelect?: (movieId: number) => void
}

export default function MovieSearch({ onClose, onSelect }: MovieSearchProps) {
  const [query, setQuery] = useState('')
  const debouncedQuery = useDebounce(query, 300)
  const inputRef = useRef<HTMLInputElement>(null)
  const navigate = useNavigate()

  const { data: suggestions, isLoading } = useMovieSuggestions(debouncedQuery)

  useEffect(() => {
    inputRef.current?.focus()
  }, [])

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onClose()
      }
    }

    document.addEventListener('keydown', handleKeyDown)
    return () => document.removeEventListener('keydown', handleKeyDown)
  }, [onClose])

  const handleSelect = (movieId: number) => {
    if (onSelect) {
      onSelect(movieId)
    } else {
      navigate(`/movie/${movieId}`)
    }
    onClose()
  }

  return (
    <>
      {/* Backdrop */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        onClick={onClose}
        className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50"
      />

      {/* Search modal */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -20 }}
        className="fixed top-20 left-1/2 -translate-x-1/2 w-full max-w-2xl px-4 z-50"
      >
        <div className="bg-surface border border-border rounded-card shadow-xl overflow-hidden">
          {/* Search input */}
          <div className="flex items-center gap-3 px-4 py-3 border-b border-border">
            <Search className="w-5 h-5 text-text-muted" />
            <input
              ref={inputRef}
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search for a movie..."
              className="flex-1 bg-transparent text-text-primary placeholder-text-muted outline-none"
            />
            {query && (
              <button
                onClick={() => setQuery('')}
                className="p-1 text-text-muted hover:text-text-primary transition-colors"
              >
                <X className="w-4 h-4" />
              </button>
            )}
          </div>

          {/* Results */}
          <div className="max-h-96 overflow-y-auto">
            {isLoading && (
              <div className="p-4 text-center text-text-secondary">
                Searching...
              </div>
            )}

            {!isLoading && suggestions && suggestions.length > 0 && (
              <div className="py-2">
                {suggestions.map((movie) => (
                  <button
                    key={movie.id}
                    onClick={() => handleSelect(movie.id)}
                    className="w-full flex items-center gap-3 px-4 py-3 hover:bg-surface-light transition-colors text-left"
                  >
                    {movie.poster_url ? (
                      <img
                        src={movie.poster_url}
                        alt={movie.title}
                        className="w-10 h-14 rounded object-cover"
                      />
                    ) : (
                      <div className="w-10 h-14 rounded bg-surface-light flex items-center justify-center">
                        <Film className="w-4 h-4 text-text-muted" />
                      </div>
                    )}
                    <div>
                      <div className="font-medium text-text-primary">
                        {movie.title}
                      </div>
                      {movie.year && (
                        <div className="text-sm text-text-secondary">
                          {movie.year}
                        </div>
                      )}
                    </div>
                  </button>
                ))}
              </div>
            )}

            {!isLoading && query && (!suggestions || suggestions.length === 0) && (
              <div className="p-8 text-center">
                <Film className="w-12 h-12 text-text-muted mx-auto mb-3" />
                <p className="text-text-secondary">No movies found</p>
              </div>
            )}

            {!query && (
              <div className="p-8 text-center">
                <p className="text-text-secondary">Start typing to search...</p>
              </div>
            )}
          </div>
        </div>
      </motion.div>
    </>
  )
}
