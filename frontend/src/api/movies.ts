import { useQuery } from '@tanstack/react-query'
import { apiClient } from './client'
import type {
  MovieSummary,
  MovieDetail,
  PaginatedResponse,
  SearchSuggestion,
  SimilarMovie,
} from '../types'

// List movies with filters
export function useMovies(params: {
  page?: number
  page_size?: number
  genre?: string
  decade?: string
  rating_min?: number
  rating_max?: number
  sort_by?: string
  sort_order?: string
}) {
  return useQuery({
    queryKey: ['movies', params],
    queryFn: () =>
      apiClient.get<PaginatedResponse<MovieSummary>>('/movies', params),
  })
}

// Search movies
export function useMovieSearch(query: string, page = 1) {
  return useQuery({
    queryKey: ['movies', 'search', query, page],
    queryFn: () =>
      apiClient.get<PaginatedResponse<MovieSummary>>('/movies/search', {
        q: query,
        page,
      }),
    enabled: query.length > 0,
  })
}

// Get search suggestions
export function useMovieSuggestions(query: string) {
  return useQuery({
    queryKey: ['movies', 'suggestions', query],
    queryFn: () =>
      apiClient.get<SearchSuggestion[]>('/movies/suggestions', {
        q: query,
        limit: 5,
      }),
    enabled: query.length >= 2,
  })
}

// Get single movie
export function useMovie(movieId: number | undefined) {
  return useQuery({
    queryKey: ['movie', movieId],
    queryFn: () => apiClient.get<MovieDetail>(`/movies/${movieId}`),
    enabled: !!movieId,
  })
}

// Get similar movies
export function useSimilarMovies(movieId: number | undefined, topN = 10) {
  return useQuery({
    queryKey: ['movies', movieId, 'similar', topN],
    queryFn: () =>
      apiClient.get<SimilarMovie[]>(`/movies/${movieId}/similar`, {
        top_n: topN,
      }),
    enabled: !!movieId,
  })
}

// Discover endpoints
export function useTrendingMovies(limit = 20) {
  return useQuery({
    queryKey: ['discover', 'trending', limit],
    queryFn: () =>
      apiClient.get<MovieSummary[]>('/discover/trending', { limit }),
  })
}

export function useTopRatedMovies(limit = 20, minVotes = 100) {
  return useQuery({
    queryKey: ['discover', 'top-rated', limit, minVotes],
    queryFn: () =>
      apiClient.get<MovieSummary[]>('/discover/top-rated', {
        limit,
        min_votes: minVotes,
      }),
  })
}

export function useMoviesByGenre(genre: string, page = 1) {
  return useQuery({
    queryKey: ['discover', 'genre', genre, page],
    queryFn: () =>
      apiClient.get<PaginatedResponse<MovieSummary>>(`/discover/by-genre/${genre}`, {
        page,
      }),
    enabled: !!genre,
  })
}

export function useMoviesByDecade(decade: string, page = 1) {
  return useQuery({
    queryKey: ['discover', 'decade', decade, page],
    queryFn: () =>
      apiClient.get<PaginatedResponse<MovieSummary>>(`/discover/by-decade/${decade}`, {
        page,
      }),
    enabled: !!decade,
  })
}

export function useAvailableFilters() {
  return useQuery({
    queryKey: ['discover', 'filters'],
    queryFn: () =>
      apiClient.get<{
        genres: string[]
        decades: string[]
        rating_range: { min: number; max: number }
      }>('/discover/filters'),
  })
}

export function useRandomMovies(count = 5, genre?: string, minRating?: number) {
  return useQuery({
    queryKey: ['discover', 'random', count, genre, minRating],
    queryFn: () =>
      apiClient.get<MovieSummary[]>('/discover/random', {
        count,
        genre,
        min_rating: minRating,
      }),
  })
}
