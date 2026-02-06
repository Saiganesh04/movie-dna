// Movie Types
export interface MovieSummary {
  id: number
  tmdb_id: number
  title: string
  release_date: string | null
  vote_average: number | null
  poster_path: string | null
  primary_genre: string | null
  year?: number
  poster_url?: string
}

export interface MovieDetail extends MovieSummary {
  original_title: string | null
  overview: string | null
  tagline: string | null
  runtime: number | null
  vote_count: number | null
  popularity: number | null
  backdrop_path: string | null
  original_language: string | null
  status: string | null
  budget: number | null
  revenue: number | null
  genres: Genre[]
  director: PersonSummary | null
  keywords: Keyword[]
  dna_profile: DNAProfile | null
  emotional_arc: EmotionalArc | null
  decade?: string
  backdrop_url?: string
}

export interface Genre {
  id: number
  tmdb_id: number
  name: string
}

export interface Keyword {
  id: number
  keyword: string
}

export interface PersonSummary {
  id: number
  tmdb_id: number
  name: string
  profile_path: string | null
}

// DNA Types
export interface DNAProfile {
  id: number
  movie_id: number
  pacing: number
  emotional_depth: number
  visual_style: number
  dialogue_density: number
  complexity: number
  tension: number
  humor: number
  action_intensity: number
  originality: number
  rewatchability: number
  soundtrack: number
  depth: number
  ai_tagline: string | null
  generated_at: string
}

export interface DNADimension {
  name: string
  value: number
  label: string
  description: string
}

export interface DNAComparison {
  movie_a_id: number
  movie_a_title: string
  movie_a_dna: Record<string, number>
  movie_b_id: number
  movie_b_title: string
  movie_b_dna: Record<string, number>
  similarity: number
  dimension_differences: Record<string, number>
  most_similar_dimensions: string[]
  most_different_dimensions: string[]
}

// Emotional Arc Types
export interface EmotionalArc {
  id: number
  movie_id: number
  arc_data: number[]
  generated_at: string
  peak_intensity?: number
  peak_position?: number
  average_intensity?: number
  volatility?: number
}

export interface ArcPoint {
  position: number
  intensity: number
  label: string
}

// Galaxy Types
export interface GalaxyPoint {
  id: number
  tmdb_id: number
  title: string
  x: number
  y: number
  genre: string | null
  genres: string[]
  rating: number | null
  year: number | null
  poster_path: string | null
  node_size: number
}

export interface GalaxyEdge {
  source: number
  target: number
  similarity: number
}

export interface GalaxyData {
  nodes: GalaxyPoint[]
  edges: GalaxyEdge[]
  total_movies: number
  filtered_movies: number
  edge_threshold: number
  available_genres: string[]
  available_decades: string[]
  rating_range: [number, number]
}

export interface GalaxyFilters {
  genre?: string
  genres?: string[]
  decade?: string
  decades?: string[]
  rating_min?: number
  rating_max?: number
  search?: string
}

// Mood Types
export interface MoodProfile {
  id: string
  label: string
  emoji: string
  description: string
  weights: Record<string, number>
}

export interface EnergyLevel {
  id: string
  label: string
  description: string
  adjustments: Record<string, number>
}

export interface CompanyProfile {
  id: string
  label: string
  description: string
  adjustments: Record<string, number>
}

export interface MoodMatchRequest {
  mood: string
  energy: string
  company: string
  top_n: number
  genre?: string
  decade?: string
  min_rating?: number
}

export interface MoodResult {
  movie: MovieSummary
  match_score: number
  match_explanation: string
  top_matching_dimensions: string[]
}

export interface MoodMatchResponse {
  mood: MoodProfile
  energy: EnergyLevel
  company: CompanyProfile
  results: MoodResult[]
  total_considered: number
}

export interface MoodProfilesResponse {
  moods: MoodProfile[]
  energy_levels: EnergyLevel[]
  company_options: CompanyProfile[]
}

// Blend Types
export interface BlendRequest {
  movie_a_id: number
  movie_b_id: number
  top_n: number
}

export interface BlendResult {
  movie: MovieSummary
  similarity_to_midpoint: number
  distance_from_a: number
  distance_from_b: number
}

export interface BlendedDNA {
  pacing: number
  emotional_depth: number
  visual_style: number
  dialogue_density: number
  complexity: number
  tension: number
  humor: number
  action_intensity: number
  originality: number
  rewatchability: number
  soundtrack: number
  depth: number
}

export interface BlendResponse {
  movie_a: MovieSummary
  movie_a_dna: Record<string, number>
  movie_b: MovieSummary
  movie_b_dna: Record<string, number>
  blended_dna: BlendedDNA
  results: BlendResult[]
  blend_description: string
}

// Director Types
export interface DirectorSummary {
  id: number
  tmdb_id: number
  name: string
  profile_path: string | null
  film_count: number
  avg_rating: number
}

export interface DirectorDNA {
  pacing: number
  emotional_depth: number
  visual_style: number
  dialogue_density: number
  complexity: number
  tension: number
  humor: number
  action_intensity: number
  originality: number
  rewatchability: number
  soundtrack: number
  depth: number
  film_count: number
  signature_dimensions: string[]
}

export interface DirectorResponse {
  id: number
  tmdb_id: number
  name: string
  profile_path: string | null
  biography: string | null
  birthday: string | null
  place_of_birth: string | null
  dna: DirectorDNA | null
  filmography: MovieSummary[]
  total_films: number
  avg_rating: number
  top_genres: string[]
}

export interface DirectorComparison {
  director_a: DirectorSummary
  director_a_dna: DirectorDNA
  director_b: DirectorSummary
  director_b_dna: DirectorDNA
  style_similarity: number
  dimension_comparison: Record<string, { a: number; b: number; diff: number }>
  most_similar_traits: string[]
  most_different_traits: string[]
  comparison_insight: string | null
}

// Search Types
export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface SearchSuggestion {
  id: number
  title: string
  year: number | null
  poster_url: string | null
  type: string
}

// Similar Movies
export interface SimilarMovie {
  movie: MovieSummary
  similarity: number
  shared_dimensions: string[]
}

// Stats
export interface DatabaseStats {
  movies: number
  dna_profiles: number
  emotional_arcs: number
  directors: number
  genres: number
  mock_mode: boolean
}
