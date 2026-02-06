import { HTMLAttributes } from 'react'
import { clsx } from 'clsx'

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: 'default' | 'primary' | 'secondary' | 'success' | 'warning' | 'danger'
  size?: 'sm' | 'md'
}

export default function Badge({
  className,
  variant = 'default',
  size = 'md',
  children,
  ...props
}: BadgeProps) {
  const baseStyles = 'inline-flex items-center font-medium rounded-badge'

  const variants = {
    default: 'bg-surface-light text-text-secondary',
    primary: 'bg-primary/20 text-primary',
    secondary: 'bg-rose/20 text-rose',
    success: 'bg-emerald-500/20 text-emerald-400',
    warning: 'bg-amber/20 text-amber',
    danger: 'bg-red-500/20 text-red-400',
  }

  const sizes = {
    sm: 'px-2 py-0.5 text-xs',
    md: 'px-3 py-1 text-sm',
  }

  return (
    <span
      className={clsx(baseStyles, variants[variant], sizes[size], className)}
      {...props}
    >
      {children}
    </span>
  )
}
