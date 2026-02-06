import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Sparkles, ChevronRight, Trophy } from 'lucide-react'
import { useMoodProfiles, useMoodMatch } from '../api/mood'
import Button from '../components/ui/Button'
import Slider from '../components/ui/Slider'
import MovieCard from '../components/movies/MovieCard'
import { PageLoader } from '../components/ui/LoadingSpinner'
import type { MoodProfile, MoodMatchResponse } from '../types'

const energyLabels: Record<string, string> = {
  low: 'Chill vibes',
  medium: 'Balanced',
  high: 'Let\'s go!',
}

const companyLabels: Record<string, { label: string; emoji: string }> = {
  alone: { label: 'Just me', emoji: '🎧' },
  date: { label: 'Date night', emoji: '💑' },
  friends: { label: 'With friends', emoji: '👥' },
  family: { label: 'Family time', emoji: '👨‍👩‍👧‍👦' },
}

export default function MoodPage() {
  const [selectedMood, setSelectedMood] = useState<string | null>(null)
  const [energy, setEnergy] = useState(50)
  const [company, setCompany] = useState('alone')
  const [results, setResults] = useState<MoodMatchResponse | null>(null)

  const { data: profiles, isLoading: profilesLoading } = useMoodProfiles()
  const moodMutation = useMoodMatch()

  const getEnergyLevel = (value: number): string => {
    if (value < 33) return 'low'
    if (value < 66) return 'medium'
    return 'high'
  }

  const handleSubmit = async () => {
    if (!selectedMood) return

    const result = await moodMutation.mutateAsync({
      mood: selectedMood,
      energy: getEnergyLevel(energy),
      company,
      top_n: 10,
    })

    setResults(result)
  }

  const handleReset = () => {
    setSelectedMood(null)
    setEnergy(50)
    setCompany('alone')
    setResults(null)
  }

  if (profilesLoading) {
    return <PageLoader />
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
            What are you in the <span className="gradient-text">mood</span> for?
          </motion.h1>
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="text-text-secondary"
          >
            Tell us how you feel. We'll find the perfect movie.
          </motion.p>
        </div>

        <AnimatePresence mode="wait">
          {!results ? (
            <motion.div
              key="form"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="space-y-10"
            >
              {/* Mood Selection */}
              <section>
                <h2 className="text-lg font-semibold mb-4">1. Pick a mood</h2>
                <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
                  {profiles?.moods.map((mood) => (
                    <button
                      key={mood.id}
                      onClick={() => setSelectedMood(mood.id)}
                      className={`p-4 rounded-card text-center transition-all ${
                        selectedMood === mood.id
                          ? 'bg-primary/20 border-2 border-primary'
                          : 'bg-surface border border-border hover:border-primary/50'
                      }`}
                    >
                      <span className="text-3xl mb-2 block">{mood.emoji}</span>
                      <span className="text-sm font-medium">{mood.label}</span>
                    </button>
                  ))}
                </div>
              </section>

              {/* Energy Level */}
              <section>
                <h2 className="text-lg font-semibold mb-4">2. Energy level</h2>
                <div className="bg-surface p-6 rounded-card border border-border">
                  <Slider
                    value={energy}
                    onChange={(e) => setEnergy(Number(e.target.value))}
                    min={0}
                    max={100}
                    formatValue={(v) => energyLabels[getEnergyLevel(v)]}
                  />
                </div>
              </section>

              {/* Company */}
              <section>
                <h2 className="text-lg font-semibold mb-4">3. Who's watching?</h2>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                  {Object.entries(companyLabels).map(([key, { label, emoji }]) => (
                    <button
                      key={key}
                      onClick={() => setCompany(key)}
                      className={`p-4 rounded-card text-center transition-all ${
                        company === key
                          ? 'bg-primary/20 border-2 border-primary'
                          : 'bg-surface border border-border hover:border-primary/50'
                      }`}
                    >
                      <span className="text-2xl mb-2 block">{emoji}</span>
                      <span className="text-sm font-medium">{label}</span>
                    </button>
                  ))}
                </div>
              </section>

              {/* Submit */}
              <div className="text-center pt-6">
                <Button
                  size="lg"
                  onClick={handleSubmit}
                  disabled={!selectedMood || moodMutation.isPending}
                  isLoading={moodMutation.isPending}
                >
                  <Sparkles className="w-5 h-5 mr-2" />
                  Find My Movie
                  <ChevronRight className="w-4 h-4 ml-2" />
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
                <div>
                  <h2 className="text-2xl font-bold">
                    <span className="text-3xl mr-2">{results.mood.emoji}</span>
                    {results.mood.label} Movies
                  </h2>
                  <p className="text-text-secondary">
                    {results.energy.label} energy • {companyLabels[results.company.id]?.label}
                  </p>
                </div>
                <Button variant="ghost" onClick={handleReset}>
                  Start over
                </Button>
              </div>

              {/* Results list */}
              <div className="space-y-4">
                {results.results.map((result, index) => (
                  <motion.div
                    key={result.movie.id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.1 }}
                    className="flex items-start gap-4 p-4 bg-surface rounded-card border border-border"
                  >
                    {/* Rank */}
                    <div className="flex-shrink-0 w-12 text-center">
                      {index === 0 ? (
                        <Trophy className="w-8 h-8 text-amber mx-auto" />
                      ) : (
                        <span className="text-2xl font-bold text-text-muted">
                          #{index + 1}
                        </span>
                      )}
                    </div>

                    {/* Movie card */}
                    <div className="flex-shrink-0">
                      <MovieCard movie={result.movie} size="sm" showGenre={false} />
                    </div>

                    {/* Match info */}
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-3 mb-2">
                        <span className="font-mono text-lg font-bold text-primary">
                          {result.match_score.toFixed(0)}%
                        </span>
                        <span className="text-sm text-text-secondary">match</span>
                      </div>
                      <p className="text-sm text-text-secondary">
                        {result.match_explanation}
                      </p>
                      {result.top_matching_dimensions.length > 0 && (
                        <div className="flex gap-2 mt-2">
                          {result.top_matching_dimensions.map((dim) => (
                            <span
                              key={dim}
                              className="px-2 py-0.5 text-xs bg-primary/10 text-primary rounded"
                            >
                              {dim.replace('_', ' ')}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  </motion.div>
                ))}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}
