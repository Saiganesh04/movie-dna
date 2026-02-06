import { clsx } from 'clsx'

interface ScoreRingProps {
  score: number
  maxScore?: number
  size?: 'sm' | 'md' | 'lg'
  showLabel?: boolean
  label?: string
  className?: string
}

export default function ScoreRing({
  score,
  maxScore = 10,
  size = 'md',
  showLabel = false,
  label,
  className,
}: ScoreRingProps) {
  const percentage = (score / maxScore) * 100
  const circumference = 2 * Math.PI * 45 // radius of 45
  const strokeDashoffset = circumference - (percentage / 100) * circumference

  const sizes = {
    sm: { width: 40, fontSize: 'text-xs', strokeWidth: 4 },
    md: { width: 60, fontSize: 'text-sm', strokeWidth: 5 },
    lg: { width: 80, fontSize: 'text-lg', strokeWidth: 6 },
  }

  const { width, fontSize, strokeWidth } = sizes[size]

  // Color based on score
  const getColor = (score: number, max: number) => {
    const ratio = score / max
    if (ratio >= 0.8) return '#10b981' // emerald
    if (ratio >= 0.6) return '#84cc16' // lime
    if (ratio >= 0.4) return '#eab308' // amber
    return '#ef4444' // red
  }

  const color = getColor(score, maxScore)

  return (
    <div className={clsx('flex flex-col items-center gap-1', className)}>
      <div className="relative" style={{ width, height: width }}>
        <svg
          className="transform -rotate-90"
          width={width}
          height={width}
          viewBox="0 0 100 100"
        >
          {/* Background circle */}
          <circle
            cx="50"
            cy="50"
            r="45"
            fill="transparent"
            stroke="#1a1a2e"
            strokeWidth={strokeWidth}
          />
          {/* Progress circle */}
          <circle
            cx="50"
            cy="50"
            r="45"
            fill="transparent"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            className="transition-all duration-500 ease-out"
          />
        </svg>
        {/* Score text */}
        <div className="absolute inset-0 flex items-center justify-center">
          <span className={clsx('font-mono font-bold', fontSize)} style={{ color }}>
            {score.toFixed(1)}
          </span>
        </div>
      </div>
      {showLabel && label && (
        <span className="text-xs text-text-secondary">{label}</span>
      )}
    </div>
  )
}
