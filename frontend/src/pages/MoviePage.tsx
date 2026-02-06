import { useParams, Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ArrowLeft, Star, Clock, Calendar, Film, Dna } from 'lucide-react'
import { useMovie, useSimilarMovies } from '../api/movies'
import { PageLoader } from '../components/ui/LoadingSpinner'
import Badge from '../components/ui/Badge'
import RadarChart from '../components/dna/RadarChart'
import DNABreakdown from '../components/dna/DNABreakdown'
import ArcChart from '../components/arcs/ArcChart'
import { MovieScroll } from '../components/movies/MovieGrid'
import { formatRuntime, formatCurrency, formatYear } from '../utils/formatters'

export default function MoviePage() {
  const { id } = useParams<{ id: string }>()
  const movieId = id ? parseInt(id) : undefined

  const { data: movie, isLoading, error } = useMovie(movieId)
  const { data: similar } = useSimilarMovies(movieId)

  if (isLoading) {
    return <PageLoader />
  }

  if (error || !movie) {
    return (
      <div className="min-h-screen pt-24 px-4">
        <div className="max-w-4xl mx-auto text-center">
          <h1 className="text-2xl font-bold mb-4">Movie not found</h1>
          <Link to="/" className="text-primary hover:underline">
            Go back home
          </Link>
        </div>
      </div>
    )
  }

  const posterUrl = movie.poster_path
    ? `https://image.tmdb.org/t/p/w500${movie.poster_path}`
    : null
  const backdropUrl = movie.backdrop_path
    ? `https://image.tmdb.org/t/p/original${movie.backdrop_path}`
    : null

  const dnaData = movie.dna_profile
    ? {
        pacing: movie.dna_profile.pacing,
        emotional_depth: movie.dna_profile.emotional_depth,
        visual_style: movie.dna_profile.visual_style,
        dialogue_density: movie.dna_profile.dialogue_density,
        complexity: movie.dna_profile.complexity,
        tension: movie.dna_profile.tension,
        humor: movie.dna_profile.humor,
        action_intensity: movie.dna_profile.action_intensity,
        originality: movie.dna_profile.originality,
        rewatchability: movie.dna_profile.rewatchability,
        soundtrack: movie.dna_profile.soundtrack,
        depth: movie.dna_profile.depth,
      }
    : null

  return (
    <div className="min-h-screen">
      {/* Hero with backdrop */}
      <div className="relative h-96 overflow-hidden">
        {backdropUrl && (
          <img
            src={backdropUrl}
            alt={movie.title}
            className="absolute inset-0 w-full h-full object-cover"
          />
        )}
        <div className="absolute inset-0 bg-gradient-to-t from-background via-background/60 to-transparent" />

        {/* Back button */}
        <Link
          to="/"
          className="absolute top-20 left-4 flex items-center gap-2 px-3 py-2 bg-black/40 hover:bg-black/60 rounded-button text-sm transition-colors z-10"
        >
          <ArrowLeft className="w-4 h-4" />
          Back
        </Link>
      </div>

      {/* Content */}
      <div className="max-w-6xl mx-auto px-4 -mt-32 relative z-10">
        <div className="flex flex-col md:flex-row gap-8">
          {/* Poster */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="flex-shrink-0"
          >
            {posterUrl ? (
              <img
                src={posterUrl}
                alt={movie.title}
                className="w-48 md:w-64 rounded-card shadow-2xl"
              />
            ) : (
              <div className="w-48 md:w-64 aspect-[2/3] bg-surface-light rounded-card flex items-center justify-center">
                <Film className="w-12 h-12 text-text-muted" />
              </div>
            )}
          </motion.div>

          {/* Info */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="flex-1"
          >
            {/* Title */}
            <h1 className="text-4xl font-black font-heading mb-2">{movie.title}</h1>

            {/* Metadata row */}
            <div className="flex flex-wrap items-center gap-4 text-text-secondary mb-4">
              {movie.release_date && (
                <div className="flex items-center gap-1">
                  <Calendar className="w-4 h-4" />
                  {formatYear(movie.release_date)}
                </div>
              )}
              {movie.runtime && (
                <div className="flex items-center gap-1">
                  <Clock className="w-4 h-4" />
                  {formatRuntime(movie.runtime)}
                </div>
              )}
              {movie.vote_average && (
                <div className="flex items-center gap-1">
                  <Star className="w-4 h-4 fill-amber text-amber" />
                  <span className="font-mono text-amber">
                    {movie.vote_average.toFixed(1)}
                  </span>
                  {movie.vote_count && (
                    <span className="text-sm text-text-muted">
                      ({movie.vote_count.toLocaleString()} votes)
                    </span>
                  )}
                </div>
              )}
            </div>

            {/* Genres */}
            <div className="flex flex-wrap gap-2 mb-4">
              {movie.genres.map((genre) => (
                <Badge key={genre.id}>{genre.name}</Badge>
              ))}
            </div>

            {/* Tagline */}
            {movie.tagline && (
              <p className="text-lg italic text-text-secondary mb-4">
                "{movie.tagline}"
              </p>
            )}

            {/* Director */}
            {movie.director && (
              <p className="mb-4">
                <span className="text-text-secondary">Directed by </span>
                <Link
                  to={`/directors?id=${movie.director.id}`}
                  className="text-primary hover:underline"
                >
                  {movie.director.name}
                </Link>
              </p>
            )}

            {/* Overview */}
            {movie.overview && (
              <p className="text-text-secondary leading-relaxed">{movie.overview}</p>
            )}
          </motion.div>
        </div>

        {/* DNA Section */}
        {dnaData && (
          <motion.section
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="mt-12 p-6 bg-surface rounded-card border border-border"
          >
            <div className="flex items-center gap-2 mb-6">
              <Dna className="w-5 h-5 text-primary" />
              <h2 className="text-xl font-bold font-heading">DNA Fingerprint</h2>
            </div>

            {/* AI tagline */}
            {movie.dna_profile?.ai_tagline && (
              <p className="text-text-secondary italic mb-6 p-4 bg-surface-light rounded-card border-l-2 border-primary">
                {movie.dna_profile.ai_tagline}
              </p>
            )}

            <div className="grid md:grid-cols-2 gap-8">
              {/* Radar chart */}
              <div className="flex justify-center">
                <RadarChart data={dnaData} size={300} />
              </div>

              {/* Breakdown */}
              <div>
                <DNABreakdown data={dnaData} showLabels={false} />
              </div>
            </div>
          </motion.section>
        )}

        {/* Emotional Arc */}
        {movie.emotional_arc && movie.emotional_arc.arc_data && (
          <motion.section
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="mt-8 p-6 bg-surface rounded-card border border-border"
          >
            <h2 className="text-xl font-bold font-heading mb-6">Emotional Arc</h2>
            <ArcChart data={movie.emotional_arc.arc_data} />
          </motion.section>
        )}

        {/* Similar Movies */}
        {similar && similar.length > 0 && (
          <motion.section
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="mt-8 mb-12"
          >
            <h2 className="text-xl font-bold font-heading mb-6">Similar Movies</h2>
            <MovieScroll movies={similar.map((s) => s.movie)} />
          </motion.section>
        )}
      </div>
    </div>
  )
}
