import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  Globe,
  Heart,
  Blend,
  Users,
  ArrowRight,
  Sparkles,
  Dna,
  TrendingUp,
} from 'lucide-react'
import { useTrendingMovies, useTopRatedMovies } from '../api/movies'
import { MovieScroll } from '../components/movies/MovieGrid'
import Button from '../components/ui/Button'

const features = [
  {
    icon: Globe,
    title: 'Movie Galaxy',
    description: 'Explore 500+ movies in an interactive 2D space where similar films cluster together.',
    link: '/galaxy',
    color: 'from-blue-500 to-cyan-500',
  },
  {
    icon: Heart,
    title: 'Mood Match',
    description: 'Tell us how you feel and who you\'re with. We\'ll find the perfect movie.',
    link: '/mood',
    color: 'from-pink-500 to-rose-500',
  },
  {
    icon: Blend,
    title: 'Movie Blend',
    description: 'Pick two favorite movies. Discover what lives between them.',
    link: '/blend',
    color: 'from-purple-500 to-violet-500',
  },
  {
    icon: Users,
    title: 'Director DNA',
    description: 'Compare filmmakers\' styles quantitatively. Who\'s more visual? More complex?',
    link: '/directors',
    color: 'from-amber-500 to-orange-500',
  },
]

export default function HomePage() {
  const { data: trending, isLoading: trendingLoading } = useTrendingMovies(10)
  const { data: topRated, isLoading: topRatedLoading } = useTopRatedMovies(10)

  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <section className="relative min-h-[80vh] flex items-center justify-center overflow-hidden pt-16">
        {/* Animated background */}
        <div className="absolute inset-0 overflow-hidden">
          <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-primary/20 rounded-full blur-[128px] animate-pulse-slow" />
          <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-purple-500/20 rounded-full blur-[128px] animate-pulse-slow delay-1000" />
        </div>

        <div className="relative z-10 max-w-5xl mx-auto px-4 text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            {/* Badge */}
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-badge bg-primary/10 border border-primary/20 mb-8">
              <Dna className="w-4 h-4 text-primary" />
              <span className="text-sm text-primary">AI-Powered Movie Analysis</span>
            </div>

            {/* Main headline */}
            <h1 className="text-5xl sm:text-6xl lg:text-7xl font-black font-heading mb-6">
              Every movie has a{' '}
              <span className="gradient-text">DNA</span>
            </h1>

            <p className="text-xl text-text-secondary max-w-2xl mx-auto mb-10">
              Discover films through their unique fingerprints. 12 dimensions. 500+ movies.
              Powered by AI. This isn't a recommendation engine—it's movie intelligence.
            </p>

            {/* CTAs */}
            <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
              <Link to="/galaxy">
                <Button size="lg" className="group">
                  <Globe className="w-5 h-5 mr-2" />
                  Explore the Galaxy
                  <ArrowRight className="w-4 h-4 ml-2 group-hover:translate-x-1 transition-transform" />
                </Button>
              </Link>
              <Link to="/mood">
                <Button size="lg" variant="secondary">
                  <Sparkles className="w-5 h-5 mr-2" />
                  Find My Movie
                </Button>
              </Link>
            </div>
          </motion.div>
        </div>

        {/* Scroll indicator */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1 }}
          className="absolute bottom-8 left-1/2 -translate-x-1/2"
        >
          <div className="w-6 h-10 rounded-full border-2 border-text-muted p-1">
            <div className="w-1.5 h-2 bg-text-muted rounded-full animate-bounce mx-auto" />
          </div>
        </motion.div>
      </section>

      {/* Features Section */}
      <section className="py-24 px-4">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold font-heading mb-4">
              Four ways to discover
            </h2>
            <p className="text-text-secondary max-w-xl mx-auto">
              Traditional recommendations tell you what to watch. CineMind shows you why.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {features.map((feature, index) => (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: index * 0.1 }}
              >
                <Link to={feature.link}>
                  <div className="group p-6 rounded-card bg-surface border border-border hover:border-primary/50 transition-colors h-full">
                    <div className={`w-12 h-12 rounded-card bg-gradient-to-br ${feature.color} flex items-center justify-center mb-4`}>
                      <feature.icon className="w-6 h-6 text-white" />
                    </div>
                    <h3 className="text-xl font-semibold mb-2 group-hover:text-primary transition-colors">
                      {feature.title}
                    </h3>
                    <p className="text-text-secondary">
                      {feature.description}
                    </p>
                  </div>
                </Link>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Trending Section */}
      <section className="py-16 px-4 bg-surface">
        <div className="max-w-7xl mx-auto">
          <div className="flex items-center gap-2 mb-6">
            <TrendingUp className="w-5 h-5 text-primary" />
            <h2 className="text-xl font-bold font-heading">Trending Now</h2>
          </div>
          <MovieScroll movies={trending} isLoading={trendingLoading} />
        </div>
      </section>

      {/* Top Rated Section */}
      <section className="py-16 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="flex items-center gap-2 mb-6">
            <Sparkles className="w-5 h-5 text-amber" />
            <h2 className="text-xl font-bold font-heading">Top Rated</h2>
          </div>
          <MovieScroll movies={topRated} isLoading={topRatedLoading} />
        </div>
      </section>

      {/* How it works */}
      <section className="py-24 px-4 bg-surface">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-3xl font-bold font-heading mb-4">
            How Movie DNA Works
          </h2>
          <p className="text-text-secondary max-w-2xl mx-auto mb-12">
            We analyze every movie across 12 unique dimensions using real data from TMDB and AI-powered analysis.
          </p>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-6 mb-12">
            {['Pacing', 'Complexity', 'Visual Style', 'Emotional Depth'].map((dim) => (
              <div key={dim} className="p-4 rounded-card bg-surface-light">
                <div className="w-10 h-10 rounded-full bg-primary/20 flex items-center justify-center mx-auto mb-3">
                  <Dna className="w-5 h-5 text-primary" />
                </div>
                <span className="text-sm font-medium">{dim}</span>
              </div>
            ))}
          </div>

          <p className="text-sm text-text-muted">
            + 8 more dimensions: Tension, Humor, Action, Originality, Rewatchability, Soundtrack, Dialogue, and Thematic Depth
          </p>

          <div className="mt-8">
            <Link to="/about">
              <Button variant="outline">
                Learn more about our methodology
                <ArrowRight className="w-4 h-4 ml-2" />
              </Button>
            </Link>
          </div>
        </div>
      </section>
    </div>
  )
}
