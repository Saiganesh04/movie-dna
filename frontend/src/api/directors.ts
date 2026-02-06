import { useQuery } from '@tanstack/react-query'
import { apiClient } from './client'
import type {
  DirectorSummary,
  DirectorResponse,
  DirectorComparison,
} from '../types'

// List directors
export function useDirectors(minFilms = 3) {
  return useQuery({
    queryKey: ['directors', minFilms],
    queryFn: () =>
      apiClient.get<DirectorSummary[]>('/directors', { min_films: minFilms }),
  })
}

// Search directors
export function useDirectorSearch(query: string) {
  return useQuery({
    queryKey: ['directors', 'search', query],
    queryFn: () =>
      apiClient.get<DirectorSummary[]>('/directors/search', {
        q: query,
        limit: 10,
      }),
    enabled: query.length >= 2,
  })
}

// Get single director
export function useDirector(directorId: number | undefined) {
  return useQuery({
    queryKey: ['director', directorId],
    queryFn: () => apiClient.get<DirectorResponse>(`/directors/${directorId}`),
    enabled: !!directorId,
  })
}

// Compare two directors
export function useDirectorComparison(
  directorAId: number | undefined,
  directorBId: number | undefined
) {
  return useQuery({
    queryKey: ['directors', 'compare', directorAId, directorBId],
    queryFn: () =>
      apiClient.get<DirectorComparison>(
        `/directors/${directorAId}/compare/${directorBId}`
      ),
    enabled: !!directorAId && !!directorBId,
  })
}
