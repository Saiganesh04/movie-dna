// Genre color mapping for visualizations
export const GENRE_COLORS: Record<string, string> = {
  Action: '#ef4444',
  Adventure: '#f97316',
  Animation: '#84cc16',
  Comedy: '#eab308',
  Crime: '#6b7280',
  Documentary: '#06b6d4',
  Drama: '#6366f1',
  Family: '#f472b6',
  Fantasy: '#a855f7',
  History: '#92400e',
  Horror: '#991b1b',
  Music: '#ec4899',
  Mystery: '#7c3aed',
  Romance: '#e11d48',
  'Science Fiction': '#2dd4bf',
  Thriller: '#dc2626',
  War: '#78716c',
  Western: '#d97706',
}

// DNA dimension colors
export const DNA_COLORS: Record<string, string> = {
  pacing: '#f97316',
  emotional_depth: '#ec4899',
  visual_style: '#8b5cf6',
  dialogue_density: '#06b6d4',
  complexity: '#6366f1',
  tension: '#ef4444',
  humor: '#eab308',
  action_intensity: '#f43f5e',
  originality: '#14b8a6',
  rewatchability: '#84cc16',
  soundtrack: '#a855f7',
  depth: '#3b82f6',
}

// Get genre color with fallback
export function getGenreColor(genre: string): string {
  return GENRE_COLORS[genre] || '#6b7280'
}

// Get DNA dimension color
export function getDNAColor(dimension: string): string {
  return DNA_COLORS[dimension] || '#6366f1'
}

// Convert hex to RGB
export function hexToRgb(hex: string): { r: number; g: number; b: number } {
  const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex)
  return result
    ? {
        r: parseInt(result[1], 16),
        g: parseInt(result[2], 16),
        b: parseInt(result[3], 16),
      }
    : { r: 99, g: 102, b: 241 }
}

// Get color with alpha
export function colorWithAlpha(hex: string, alpha: number): string {
  const { r, g, b } = hexToRgb(hex)
  return `rgba(${r}, ${g}, ${b}, ${alpha})`
}
