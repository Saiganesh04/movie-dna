import { useQuery, useMutation } from '@tanstack/react-query'
import { apiClient } from './client'
import type {
  MoodMatchRequest,
  MoodMatchResponse,
  MoodProfilesResponse,
} from '../types'

// Get available mood profiles
export function useMoodProfiles() {
  return useQuery({
    queryKey: ['mood', 'profiles'],
    queryFn: () => apiClient.get<MoodProfilesResponse>('/mood/profiles'),
  })
}

// Match mood to movies
export function useMoodMatch() {
  return useMutation({
    mutationFn: (request: MoodMatchRequest) =>
      apiClient.post<MoodMatchResponse>('/mood/match', request),
  })
}
