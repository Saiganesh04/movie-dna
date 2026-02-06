import { useState } from 'react'
import { motion } from 'framer-motion'
import { Search, Users } from 'lucide-react'
import { useDirectors, useDirectorSearch } from '../api/directors'
import { useDebounce } from '../hooks/useDebounce'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import { PageLoader } from '../components/ui/LoadingSpinner'
import type { DirectorSummary } from '../types'

export default function DirectorsPage() {
  const [searchQuery, setSearchQuery] = useState('')
  const debouncedQuery = useDebounce(searchQuery, 300)

  const { data: directors, isLoading } = useDirectors(3)
  const { data: searchResults } = useDirectorSearch(debouncedQuery)

  const displayedDirectors = debouncedQuery ? searchResults : directors

  if (isLoading) {
    return <PageLoader />
  }

  return (
    <div className="min-h-screen pt-24 pb-16 px-4">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-4xl font-black font-heading mb-4"
          >
            Director <span className="gradient-text">DNA</span>
          </motion.h1>
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="text-text-secondary"
          >
            Explore and compare filmmakers' unique styles through their aggregated movie DNA.
          </motion.p>
        </div>

        {/* Search */}
        <div className="max-w-md mx-auto mb-12">
          <div className="relative">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-text-muted" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search directors..."
              className="w-full pl-12 pr-4 py-3 bg-surface border border-border rounded-card focus:outline-none focus:border-primary transition-colors"
            />
          </div>
        </div>

        {/* Director grid */}
        {displayedDirectors && displayedDirectors.length > 0 ? (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
            {displayedDirectors.map((director, index) => (
              <motion.div
                key={director.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.05 }}
              >
                <DirectorCard director={director} />
              </motion.div>
            ))}
          </div>
        ) : (
          <div className="text-center py-16">
            <Users className="w-12 h-12 text-text-muted mx-auto mb-4" />
            <p className="text-text-secondary">
              {searchQuery ? 'No directors found' : 'No directors in database yet'}
            </p>
          </div>
        )}
      </div>
    </div>
  )
}

function DirectorCard({ director }: { director: DirectorSummary }) {
  const profileUrl = director.profile_path
    ? `https://image.tmdb.org/t/p/w185${director.profile_path}`
    : null

  return (
    <Card hover className="p-4">
      <div className="flex flex-col items-center text-center">
        {profileUrl ? (
          <img
            src={profileUrl}
            alt={director.name}
            className="w-24 h-24 rounded-full object-cover mb-3"
          />
        ) : (
          <div className="w-24 h-24 rounded-full bg-surface-light flex items-center justify-center mb-3">
            <Users className="w-8 h-8 text-text-muted" />
          </div>
        )}
        <h3 className="font-semibold mb-1">{director.name}</h3>
        <p className="text-sm text-text-secondary mb-2">
          {director.film_count} films
        </p>
        <div className="flex items-center gap-1 text-amber text-sm">
          <span className="font-mono">{director.avg_rating.toFixed(1)}</span>
          <span className="text-text-muted">avg</span>
        </div>
      </div>
    </Card>
  )
}
