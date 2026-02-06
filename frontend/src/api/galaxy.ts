import { useQuery } from '@tanstack/react-query'
import { apiClient } from './client'
import type { GalaxyData, GalaxyFilters } from '../types'

// Get galaxy data
export function useGalaxy(filters?: GalaxyFilters, edgeThreshold = 0.92) {
  return useQuery({
    queryKey: ['galaxy', filters, edgeThreshold],
    queryFn: () =>
      apiClient.get<GalaxyData>('/galaxy', {
        genre: filters?.genre,
        genres: filters?.genres?.join(','),
        decade: filters?.decade,
        decades: filters?.decades?.join(','),
        rating_min: filters?.rating_min,
        rating_max: filters?.rating_max,
        search: filters?.search,
        edge_threshold: edgeThreshold,
      }),
  })
}

// Get galaxy stats
export function useGalaxyStats() {
  return useQuery({
    queryKey: ['galaxy', 'stats'],
    queryFn: () =>
      apiClient.get<{
        total_movies: number
        total_edges: number
        avg_connections_per_movie: number
        genre_distribution: Record<string, number>
        decade_distribution: Record<string, number>
        rating_distribution: Record<string, number>
      }>('/galaxy/stats'),
  })
}
