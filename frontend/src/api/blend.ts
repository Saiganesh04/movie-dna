import { useMutation } from '@tanstack/react-query'
import { apiClient } from './client'
import type { BlendRequest, BlendResponse } from '../types'

// Blend two movies
export function useBlendMovies() {
  return useMutation({
    mutationFn: (request: BlendRequest) =>
      apiClient.post<BlendResponse>('/blend', request),
  })
}
