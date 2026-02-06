import { useQuery } from '@tanstack/react-query'
import { apiClient } from './client'
import type { EmotionalArc, ArcPoint } from '../types'

// Get emotional arc for a movie
export function useEmotionalArc(movieId: number | undefined) {
  return useQuery({
    queryKey: ['arc', movieId],
    queryFn: () =>
      apiClient.get<EmotionalArc & {
        peak_intensity: number
        peak_position: number
        average_intensity: number
        volatility: number
      }>(`/arcs/${movieId}`),
    enabled: !!movieId,
  })
}

// Get labeled arc
export function useLabeledArc(movieId: number | undefined) {
  return useQuery({
    queryKey: ['arc', movieId, 'labeled'],
    queryFn: () =>
      apiClient.get<{
        movie_id: number
        movie_title: string
        points: ArcPoint[]
        peak_intensity: number
        peak_position: number
        peak_label: string
      }>(`/arcs/${movieId}/labeled`),
    enabled: !!movieId,
  })
}

// Compare multiple arcs
export function useArcComparison(movieIds: number[]) {
  return useQuery({
    queryKey: ['arcs', 'compare', movieIds],
    queryFn: () =>
      apiClient.get<{
        arcs: Array<{
          movie_id: number
          movie_title: string
          points: ArcPoint[]
          peak_intensity: number
          peak_position: number
          average_intensity: number
        }>
        peak_alignment: boolean
        intensity_comparison: Record<string, number>
      }>('/arcs/compare', { ids: movieIds.join(',') }),
    enabled: movieIds.length >= 2,
  })
}
