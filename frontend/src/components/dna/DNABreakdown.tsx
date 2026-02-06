import { motion } from 'framer-motion'
import { DNA_DIMENSIONS, DNA_DIMENSION_INFO, DNADimensionKey } from '../../utils/dna'
import { getDNAColor } from '../../utils/colors'

interface DNABreakdownProps {
  data: Record<string, number>
  compareData?: Record<string, number>
  showLabels?: boolean
  animated?: boolean
}

export default function DNABreakdown({
  data,
  compareData,
  showLabels = true,
  animated = true,
}: DNABreakdownProps) {
  return (
    <div className="space-y-3">
      {DNA_DIMENSIONS.map((dim, index) => {
        const info = DNA_DIMENSION_INFO[dim as DNADimensionKey]
        const value = data[dim] || 0
        const compareValue = compareData?.[dim]
        const color = getDNAColor(dim)

        return (
          <div key={dim} className="space-y-1">
            {/* Label and value */}
            <div className="flex items-center justify-between">
              <span className="text-sm text-text-secondary">{info.label}</span>
              <div className="flex items-center gap-2">
                <span
                  className="font-mono text-sm font-medium"
                  style={{ color }}
                >
                  {Math.round(value)}
                </span>
                {compareValue !== undefined && (
                  <span className="font-mono text-sm text-rose">
                    / {Math.round(compareValue)}
                  </span>
                )}
              </div>
            </div>

            {/* Bar */}
            <div className="relative h-2 bg-surface-light rounded-full overflow-hidden">
              {/* Compare bar (behind) */}
              {compareValue !== undefined && (
                <motion.div
                  initial={animated ? { width: 0 } : { width: `${compareValue}%` }}
                  animate={{ width: `${compareValue}%` }}
                  transition={{ duration: 0.5, delay: index * 0.05 + 0.2 }}
                  className="absolute inset-y-0 left-0 rounded-full opacity-50"
                  style={{ backgroundColor: '#ec4899' }}
                />
              )}

              {/* Main bar */}
              <motion.div
                initial={animated ? { width: 0 } : { width: `${value}%` }}
                animate={{ width: `${value}%` }}
                transition={{ duration: 0.5, delay: index * 0.05 }}
                className="absolute inset-y-0 left-0 rounded-full"
                style={{ backgroundColor: color }}
              />
            </div>

            {/* Scale labels */}
            {showLabels && (
              <div className="flex justify-between text-xs text-text-muted">
                <span>{info.lowLabel}</span>
                <span>{info.highLabel}</span>
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}
