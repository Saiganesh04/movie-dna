import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Star } from 'lucide-react'
import type { MovieSummary } from '../../types'
import Badge from '../ui/Badge'
import { formatYear } from '../../utils/formatters'

interface MovieCardProps {
  movie: MovieSummary
  showRating?: boolean
  showGenre?: boolean
  size?: 'sm' | 'md' | 'lg'
}

export default function MovieCard({
  movie,
  showRating = true,
  showGenre = true,
  size = 'md',
}: MovieCardProps) {
  const posterUrl = movie.poster_path
    ? `https://image.tmdb.org/t/p/w500${movie.poster_path}`
    : null

  const sizes = {
    sm: 'w-32',
    md: 'w-40',
    lg: 'w-48',
  }

  return (
    <Link to={`/movie/${movie.id}`}>
      <motion.div
        whileHover={{ y: -8 }}
        className={`${sizes[size]} group`}
      >
        {/* Poster */}
        <div className="relative aspect-[2/3] rounded-card overflow-hidden bg-surface-light mb-3">
          {posterUrl ? (
            <img
              src={posterUrl}
              alt={movie.title}
              loading="lazy"
              className="w-full h-full object-cover transition-transform duration-300 group-hover:scale-105"
            />
          ) : (
            <div className="w-full h-full flex items-center justify-center text-text-muted">
              No poster
            </div>
          )}

          {/* Overlay on hover */}
          <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />

          {/* Rating badge */}
          {showRating && movie.vote_average && (
            <div className="absolute top-2 right-2 flex items-center gap-1 px-2 py-1 rounded-badge bg-black/60 backdrop-blur-sm">
              <Star className="w-3 h-3 text-amber fill-amber" />
              <span className="text-xs font-mono font-medium text-amber">
                {movie.vote_average.toFixed(1)}
              </span>
            </div>
          )}
        </div>

        {/* Info */}
        <div className="space-y-1">
          <h3 className="font-medium text-text-primary line-clamp-2 group-hover:text-primary transition-colors">
            {movie.title}
          </h3>
          <div className="flex items-center gap-2 text-sm text-text-secondary">
            <span>{formatYear(movie.release_date)}</span>
            {showGenre && movie.primary_genre && (
              <>
                <span className="w-1 h-1 rounded-full bg-text-muted" />
                <Badge size="sm">{movie.primary_genre}</Badge>
              </>
            )}
          </div>
        </div>
      </motion.div>
    </Link>
  )
}
