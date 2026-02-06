import { InputHTMLAttributes } from 'react'
import { clsx } from 'clsx'

interface SliderProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'type'> {
  label?: string
  showValue?: boolean
  formatValue?: (value: number) => string
}

export default function Slider({
  className,
  label,
  showValue = true,
  formatValue,
  value,
  min = 0,
  max = 100,
  ...props
}: SliderProps) {
  const currentValue = Number(value) || 0
  const displayValue = formatValue ? formatValue(currentValue) : currentValue

  // Calculate fill percentage
  const percentage = ((currentValue - Number(min)) / (Number(max) - Number(min))) * 100

  return (
    <div className={clsx('space-y-2', className)}>
      {(label || showValue) && (
        <div className="flex items-center justify-between">
          {label && (
            <label className="text-sm font-medium text-text-secondary">
              {label}
            </label>
          )}
          {showValue && (
            <span className="text-sm font-mono text-primary">{displayValue}</span>
          )}
        </div>
      )}

      <div className="relative">
        <input
          type="range"
          value={value}
          min={min}
          max={max}
          className="w-full h-2 bg-surface-light rounded-full appearance-none cursor-pointer
            [&::-webkit-slider-thumb]:appearance-none
            [&::-webkit-slider-thumb]:w-4
            [&::-webkit-slider-thumb]:h-4
            [&::-webkit-slider-thumb]:rounded-full
            [&::-webkit-slider-thumb]:bg-primary
            [&::-webkit-slider-thumb]:shadow-glow
            [&::-webkit-slider-thumb]:cursor-pointer
            [&::-webkit-slider-thumb]:transition-transform
            [&::-webkit-slider-thumb]:hover:scale-110
            [&::-moz-range-thumb]:w-4
            [&::-moz-range-thumb]:h-4
            [&::-moz-range-thumb]:rounded-full
            [&::-moz-range-thumb]:bg-primary
            [&::-moz-range-thumb]:border-0
            [&::-moz-range-thumb]:cursor-pointer"
          style={{
            background: `linear-gradient(to right, #6366f1 0%, #6366f1 ${percentage}%, #1a1a2e ${percentage}%, #1a1a2e 100%)`,
          }}
          {...props}
        />
      </div>
    </div>
  )
}
