import { Link } from 'react-router-dom'
import { Sparkles, Github, Heart } from 'lucide-react'

export default function Footer() {
  return (
    <footer className="border-t border-border bg-surface">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex flex-col md:flex-row items-center justify-between gap-4">
          {/* Logo & Tagline */}
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-gradient-to-br from-primary to-purple-500 rounded-lg flex items-center justify-center">
              <Sparkles className="w-5 h-5 text-white" />
            </div>
            <div>
              <span className="font-bold font-heading gradient-text">
                CineMind
              </span>
              <p className="text-xs text-text-muted">
                Every movie has a DNA. Discover yours.
              </p>
            </div>
          </div>

          {/* Links */}
          <div className="flex items-center gap-6 text-sm text-text-secondary">
            <Link to="/about" className="hover:text-text-primary transition-colors">
              How it works
            </Link>
            <Link to="/discover" className="hover:text-text-primary transition-colors">
              Browse
            </Link>
            <a
              href="https://github.com"
              target="_blank"
              rel="noopener noreferrer"
              className="hover:text-text-primary transition-colors flex items-center gap-1"
            >
              <Github className="w-4 h-4" />
              GitHub
            </a>
          </div>

          {/* Credits */}
          <div className="flex items-center gap-1 text-sm text-text-muted">
            Made with <Heart className="w-4 h-4 text-rose-500" /> using Claude AI
          </div>
        </div>

        {/* Copyright */}
        <div className="mt-6 pt-6 border-t border-border text-center text-xs text-text-muted">
          <p>
            Data from{' '}
            <a
              href="https://www.themoviedb.org/"
              target="_blank"
              rel="noopener noreferrer"
              className="text-primary hover:underline"
            >
              TMDB
            </a>
            . AI analysis powered by{' '}
            <a
              href="https://www.anthropic.com/"
              target="_blank"
              rel="noopener noreferrer"
              className="text-primary hover:underline"
            >
              Anthropic Claude
            </a>
            .
          </p>
        </div>
      </div>
    </footer>
  )
}
