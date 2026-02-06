import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Plus, Blend, X, ArrowRight } from 'lucide-react'
import { useBlendMovies } from '../api/blend'
import Button from '../components/ui/Button'
import MovieSearch from '../components/movies/MovieSearch'
import MovieCard from '../components/movies/MovieCard'
import RadarChart from '../components/dna/RadarChart'
import { PageLoader } from '../components/ui/LoadingSpinner'
import type { MovieSummary, BlendResponse } from '../types'

export default function BlendPage() {
  const [movieA, setMovieA] = useState<MovieSummary | null>(null)
  const [movieB, setMovieB] = useState<MovieSummary | null>(null)
  const [selectingFor, setSelectingFor] = useState<'a' | 'b' | null>(null)
  const [results, setResults] = useState<BlendResponse | null>(null)

  const blendMutation = useBlendMovies()

  const handleSelectMovie = (movieId: number) => {
    // This will be called with movie ID from search
    // We'll fetch the movie data separately
  }

  const handleBlend = async () => {
    if (!movieA || !movieB) return

    const result = await blendMutation.mutateAsync({
      movie_a_id: movieA.id,
      movie_b_id: movieB.id,
      top_n: 5,
    })

    setResults(result)
  }

  const handleReset = () => {
    setMovieA(null)
    setMovieB(null)
    setResults(null)
  }

  return (
    <div className="min-h-screen pt-24 pb-16 px-4">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-4xl font-black font-heading mb-4"
          >
            What lives <span className="gradient-text">between</span> two movies?
          </motion.h1>
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="text-text-secondary"
          >
            Pick two favorite films. We'll find movies that share their combined DNA.
          </motion.p>
        </div>

        <AnimatePresence mode="wait">
          {!results ? (
            <motion.div
              key="form"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              {/* Movie selection */}
              <div className="grid md:grid-cols-2 gap-8 mb-12">
                {/* Movie A */}
                <div className="p-6 bg-surface rounded-card border border-border">
                  <h3 className="text-sm font-medium text-text-secondary mb-4">
                    Movie A
                  </h3>
                  {movieA ? (
                    <div className="relative">
                      <button
                        onClick={() => setMovieA(null)}
                        className="absolute -top-2 -right-2 p-1 bg-surface-light hover:bg-red-500/20 rounded-full z-10"
                      >
                        <X className="w-4 h-4" />
                      </button>
                      <div className="flex justify-center">
                        <MovieCard movie={movieA} showGenre={false} />
                      </div>
                    </div>
                  ) : (
                    <button
                      onClick={() => setSelectingFor('a')}
                      className="w-full aspect-[2/3] border-2 border-dashed border-border rounded-card flex flex-col items-center justify-center gap-2 hover:border-primary transition-colors"
                    >
                      <Plus className="w-8 h-8 text-text-muted" />
                      <span className="text-text-secondary">Select a movie</span>
                    </button>
                  )}
                </div>

                {/* Movie B */}
                <div className="p-6 bg-surface rounded-card border border-border">
                  <h3 className="text-sm font-medium text-text-secondary mb-4">
                    Movie B
                  </h3>
                  {movieB ? (
                    <div className="relative">
                      <button
                        onClick={() => setMovieB(null)}
                        className="absolute -top-2 -right-2 p-1 bg-surface-light hover:bg-red-500/20 rounded-full z-10"
                      >
                        <X className="w-4 h-4" />
                      </button>
                      <div className="flex justify-center">
                        <MovieCard movie={movieB} showGenre={false} />
                      </div>
                    </div>
                  ) : (
                    <button
                      onClick={() => setSelectingFor('b')}
                      className="w-full aspect-[2/3] border-2 border-dashed border-border rounded-card flex flex-col items-center justify-center gap-2 hover:border-primary transition-colors"
                    >
                      <Plus className="w-8 h-8 text-text-muted" />
                      <span className="text-text-secondary">Select a movie</span>
                    </button>
                  )}
                </div>
              </div>

              {/* Blend button */}
              <div className="text-center">
                <Button
                  size="lg"
                  onClick={handleBlend}
                  disabled={!movieA || !movieB || blendMutation.isPending}
                  isLoading={blendMutation.isPending}
                >
                  <Blend className="w-5 h-5 mr-2" />
                  Find the Blend
                </Button>
              </div>
            </motion.div>
          ) : (
            <motion.div
              key="results"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              {/* Results header */}
              <div className="flex items-center justify-between mb-8">
                <h2 className="text-2xl font-bold">The Blend</h2>
                <Button variant="ghost" onClick={handleReset}>
                  Start over
                </Button>
              </div>

              {/* DNA comparison */}
              <div className="p-6 bg-surface rounded-card border border-border mb-8">
                <h3 className="text-lg font-semibold mb-6">DNA Comparison</h3>
                <div className="flex justify-center">
                  <RadarChart
                    data={results.movie_a_dna}
                    compareData={results.movie_b_dna}
                    size={350}
                    color="#6366f1"
                    compareColor="#ec4899"
                  />
                </div>
                <div className="flex justify-center gap-8 mt-4">
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded-full bg-primary" />
                    <span className="text-sm">{results.movie_a.title}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded-full bg-rose" />
                    <span className="text-sm">{results.movie_b.title}</span>
                  </div>
                </div>
              </div>

              {/* Blend description */}
              {results.blend_description && (
                <div className="p-4 bg-primary/10 border border-primary/20 rounded-card mb-8">
                  <p className="text-text-secondary italic">
                    {results.blend_description}
                  </p>
                </div>
              )}

              {/* Results */}
              <h3 className="text-lg font-semibold mb-4">Movies at the midpoint</h3>
              <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                {results.results.map((result, index) => (
                  <motion.div
                    key={result.movie.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: index * 0.1 }}
                  >
                    <MovieCard movie={result.movie} size="sm" />
                    <div className="mt-2 text-center">
                      <span className="font-mono text-sm text-primary">
                        {(result.similarity_to_midpoint * 100).toFixed(0)}%
                      </span>
                    </div>
                  </motion.div>
                ))}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Search modal */}
      <AnimatePresence>
        {selectingFor && (
          <MovieSearch
            onClose={() => setSelectingFor(null)}
            onSelect={(movieId) => {
              // Create a minimal MovieSummary from the ID
              // In a real app, you'd fetch the full details
              const movie: MovieSummary = {
                id: movieId,
                tmdb_id: movieId,
                title: 'Selected Movie',
                release_date: null,
                vote_average: null,
                poster_path: null,
                primary_genre: null,
              }
              if (selectingFor === 'a') {
                setMovieA(movie)
              } else {
                setMovieB(movie)
              }
              setSelectingFor(null)
            }}
          />
        )}
      </AnimatePresence>
    </div>
  )
}
