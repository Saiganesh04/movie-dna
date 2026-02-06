import { motion } from 'framer-motion'
import { Dna, Database, Cpu, BarChart3, Globe, Heart, Blend, Users } from 'lucide-react'
import { DNA_DIMENSION_INFO, DNA_DIMENSIONS } from '../utils/dna'
import { getDNAColor } from '../utils/colors'

const steps = [
  {
    icon: Database,
    title: 'Data Collection',
    description:
      'We pull real movie data from TMDB — genres, keywords, runtime, ratings, popularity, and more.',
  },
  {
    icon: BarChart3,
    title: 'Algorithmic Analysis',
    description:
      'Our algorithm computes base scores for each DNA dimension using genre weights, keyword mapping, and metadata patterns.',
  },
  {
    icon: Cpu,
    title: 'AI Enhancement',
    description:
      'Azure OpenAI analyzes each movie to refine scores and generate emotional arcs, ensuring accuracy for complex films.',
  },
  {
    icon: Dna,
    title: 'DNA Profile',
    description:
      'The final 12-dimension fingerprint is normalized and stored, ready for similarity matching and discovery.',
  },
]

export default function AboutPage() {
  return (
    <div className="min-h-screen pt-24 pb-16 px-4">
      <div className="max-w-4xl mx-auto">
        {/* Hero */}
        <div className="text-center mb-16">
          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-4xl font-black font-heading mb-4"
          >
            How CineMind <span className="gradient-text">Works</span>
          </motion.h1>
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="text-text-secondary text-lg"
          >
            The methodology behind movie DNA fingerprinting
          </motion.p>
        </div>

        {/* Pipeline */}
        <section className="mb-20">
          <h2 className="text-2xl font-bold font-heading mb-8 text-center">
            The DNA Generation Pipeline
          </h2>
          <div className="grid md:grid-cols-2 gap-6">
            {steps.map((step, index) => (
              <motion.div
                key={step.title}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: index * 0.1 }}
                className="p-6 bg-surface rounded-card border border-border"
              >
                <div className="flex items-start gap-4">
                  <div className="w-12 h-12 rounded-card bg-primary/10 flex items-center justify-center flex-shrink-0">
                    <step.icon className="w-6 h-6 text-primary" />
                  </div>
                  <div>
                    <div className="text-sm text-primary font-mono mb-1">
                      Step {index + 1}
                    </div>
                    <h3 className="font-semibold mb-2">{step.title}</h3>
                    <p className="text-sm text-text-secondary">
                      {step.description}
                    </p>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </section>

        {/* Dimensions */}
        <section className="mb-20">
          <h2 className="text-2xl font-bold font-heading mb-4 text-center">
            The 12 DNA Dimensions
          </h2>
          <p className="text-text-secondary text-center mb-8 max-w-2xl mx-auto">
            Every movie is scored 0-100 on each dimension, creating a unique
            fingerprint that captures its essence.
          </p>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
            {DNA_DIMENSIONS.map((dim, index) => {
              const info = DNA_DIMENSION_INFO[dim]
              const color = getDNAColor(dim)

              return (
                <motion.div
                  key={dim}
                  initial={{ opacity: 0, y: 20 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true }}
                  transition={{ delay: index * 0.05 }}
                  className="p-4 bg-surface rounded-card border border-border"
                >
                  <div className="flex items-center gap-2 mb-2">
                    <div
                      className="w-3 h-3 rounded-full"
                      style={{ backgroundColor: color }}
                    />
                    <span className="font-medium">{info.label}</span>
                  </div>
                  <p className="text-sm text-text-secondary mb-2">
                    {info.description}
                  </p>
                  <div className="flex justify-between text-xs text-text-muted">
                    <span>{info.lowLabel}</span>
                    <span>{info.highLabel}</span>
                  </div>
                </motion.div>
              )
            })}
          </div>
        </section>

        {/* Features explanation */}
        <section>
          <h2 className="text-2xl font-bold font-heading mb-8 text-center">
            What You Can Do
          </h2>
          <div className="space-y-6">
            <FeatureExplainer
              icon={Globe}
              title="Galaxy Exploration"
              description="Navigate a 2D map where movies are positioned based on their DNA similarity. Similar films cluster together, revealing hidden connections across genres and eras. Uses t-SNE dimensionality reduction to project 12D DNA into 2D space."
            />
            <FeatureExplainer
              icon={Heart}
              title="Mood Matching"
              description="Describe your mood, energy level, and who you're with. Our algorithm weighs DNA dimensions based on your preferences — 'Mind-Blown' prioritizes complexity and originality, while 'Cozy Comfort' emphasizes rewatchability and warmth."
            />
            <FeatureExplainer
              icon={Blend}
              title="Movie Blending"
              description="Pick two movies and discover what lives at their midpoint. We compute the average DNA vector and find movies closest to that blend — revealing surprising connections between seemingly different films."
            />
            <FeatureExplainer
              icon={Users}
              title="Director DNA"
              description="Aggregate DNA profiles across a director's filmography to reveal their signature style. Compare filmmakers quantitatively — who's more visual? More dialogue-heavy? More emotionally intense?"
            />
          </div>
        </section>

        {/* Credits */}
        <section className="mt-20 text-center">
          <div className="p-8 bg-surface rounded-card border border-border">
            <h3 className="font-semibold mb-4">Built With</h3>
            <div className="flex flex-wrap justify-center gap-4 text-sm text-text-secondary">
              <span>React</span>
              <span>•</span>
              <span>FastAPI</span>
              <span>•</span>
              <span>D3.js</span>
              <span>•</span>
              <span>Azure OpenAI</span>
              <span>•</span>
              <span>TMDB API</span>
              <span>•</span>
              <span>SQLite</span>
            </div>
          </div>
        </section>
      </div>
    </div>
  )
}

function FeatureExplainer({
  icon: Icon,
  title,
  description,
}: {
  icon: typeof Globe
  title: string
  description: string
}) {
  return (
    <div className="flex gap-4 p-6 bg-surface rounded-card border border-border">
      <div className="w-12 h-12 rounded-card bg-primary/10 flex items-center justify-center flex-shrink-0">
        <Icon className="w-6 h-6 text-primary" />
      </div>
      <div>
        <h3 className="font-semibold mb-2">{title}</h3>
        <p className="text-sm text-text-secondary">{description}</p>
      </div>
    </div>
  )
}
