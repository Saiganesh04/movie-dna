// Format runtime (minutes to hours and minutes)
export function formatRuntime(minutes: number | null | undefined): string {
  if (!minutes) return 'N/A'
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  if (hours === 0) return `${mins}m`
  if (mins === 0) return `${hours}h`
  return `${hours}h ${mins}m`
}

// Format number with commas
export function formatNumber(num: number | null | undefined): string {
  if (num === null || num === undefined) return 'N/A'
  return num.toLocaleString()
}

// Format currency
export function formatCurrency(amount: number | null | undefined): string {
  if (!amount) return 'N/A'
  if (amount >= 1_000_000_000) {
    return `$${(amount / 1_000_000_000).toFixed(1)}B`
  }
  if (amount >= 1_000_000) {
    return `$${(amount / 1_000_000).toFixed(1)}M`
  }
  if (amount >= 1_000) {
    return `$${(amount / 1_000).toFixed(1)}K`
  }
  return `$${amount}`
}

// Format date
export function formatDate(dateStr: string | null | undefined): string {
  if (!dateStr) return 'N/A'
  const date = new Date(dateStr)
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
}

// Format year from date string
export function formatYear(dateStr: string | null | undefined): string {
  if (!dateStr) return 'N/A'
  return new Date(dateStr).getFullYear().toString()
}

// Format percentage
export function formatPercentage(value: number, decimals = 0): string {
  return `${value.toFixed(decimals)}%`
}

// Format rating (0-10 to display format)
export function formatRating(rating: number | null | undefined): string {
  if (rating === null || rating === undefined) return 'N/A'
  return rating.toFixed(1)
}

// Format DNA dimension name (snake_case to Title Case)
export function formatDimensionName(dimension: string): string {
  return dimension
    .split('_')
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ')
}

// Get decade from year
export function getDecade(year: number): string {
  const decadeStart = Math.floor(year / 10) * 10
  return `${decadeStart}s`
}

// Truncate text
export function truncateText(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text
  return text.slice(0, maxLength - 3) + '...'
}
