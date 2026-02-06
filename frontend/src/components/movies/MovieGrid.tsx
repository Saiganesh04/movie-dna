import type { MovieSummary } from '../../types'
import MovieCard from './MovieCard'
import EmptyState from '../ui/EmptyState'
import { PageLoader } from '../ui/LoadingSpinner'
import { Film } from 'lucide-react'

interface MovieGridProps {
  movies: MovieSummary[] | undefined
  isLoading?: boolean
  emptyMessage?: string
  columns?: 2 | 3 | 4 | 5 | 6
}

export default function MovieGrid({
  movies,
  isLoading,
  emptyMessage = 'No movies found',
  columns = 5,
}: MovieGridProps) {
  if (isLoading) {
    return <PageLoader />
  }

  if (!movies || movies.length === 0) {
    return (
      <EmptyState
        icon={<Film className="w-8 h-8 text-text-muted" />}
        title="No movies"
        description={emptyMessage}
      />
    )
  }

  const gridCols = {
    2: 'grid-cols-2',
    3: 'grid-cols-2 sm:grid-cols-3',
    4: 'grid-cols-2 sm:grid-cols-3 md:grid-cols-4',
    5: 'grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5',
    6: 'grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6',
  }

  return (
    <div className={`grid ${gridCols[columns]} gap-6`}>
      {movies.map((movie) => (
        <MovieCard key={movie.id} movie={movie} />
      ))}
    </div>
  )
}

// Horizontal scrolling version
interface MovieScrollProps {
  movies: MovieSummary[] | undefined
  isLoading?: boolean
  title?: string
}

export function MovieScroll({ movies, isLoading, title }: MovieScrollProps) {
  if (isLoading) {
    return (
      <div className="animate-pulse">
        <div className="h-6 w-32 bg-surface-light rounded mb-4" />
        <div className="flex gap-4 overflow-hidden">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="w-40 flex-shrink-0">
              <div className="aspect-[2/3] rounded-card bg-surface-light mb-3" />
              <div className="h-4 w-3/4 bg-surface-light rounded mb-2" />
              <div className="h-3 w-1/2 bg-surface-light rounded" />
            </div>
          ))}
        </div>
      </div>
    )
  }

  if (!movies || movies.length === 0) {
    return null
  }

  return (
    <div>
      {title && (
        <h2 className="text-xl font-bold font-heading mb-4">{title}</h2>
      )}
      <div className="flex gap-4 overflow-x-auto pb-4 scrollbar-hide">
        {movies.map((movie) => (
          <div key={movie.id} className="flex-shrink-0">
            <MovieCard movie={movie} />
          </div>
        ))}
      </div>
    </div>
  )
}
