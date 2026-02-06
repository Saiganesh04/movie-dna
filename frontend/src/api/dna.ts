import { useQuery } from '@tanstack/react-query'
import { apiClient } from './client'
import type { DNAProfile, DNAComparison } from '../types'

// Get DNA profile for a movie
export function useMovieDNA(movieId: number | undefined) {
  return useQuery({
    queryKey: ['dna', movieId],
    queryFn: () => apiClient.get<DNAProfile>(`/dna/${movieId}`),
    enabled: !!movieId,
  })
}

// Get DNA as vector
export function useMovieDNAVector(movieId: number | undefined) {
  return useQuery({
    queryKey: ['dna', movieId, 'vector'],
    queryFn: () =>
      apiClient.get<{
        movie_id: number
        dimensions: string[]
        values: number[]
      }>(`/dna/${movieId}/vector`),
    enabled: !!movieId,
  })
}

// Compare two movies' DNA
export function useDNAComparison(movieAId: number | undefined, movieBId: number | undefined) {
  return useQuery({
    queryKey: ['dna', 'compare', movieAId, movieBId],
    queryFn: () =>
      apiClient.get<DNAComparison>(`/dna/${movieAId}/compare/${movieBId}`),
    enabled: !!movieAId && !!movieBId,
  })
}
