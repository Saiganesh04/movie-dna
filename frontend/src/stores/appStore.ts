import { create } from 'zustand'
import type { MovieSummary } from '../types'

interface AppState {
  // Selected movie (for sidebars, modals)
  selectedMovie: MovieSummary | null
  setSelectedMovie: (movie: MovieSummary | null) => void

  // Search
  searchQuery: string
  setSearchQuery: (query: string) => void
  isSearchOpen: boolean
  setIsSearchOpen: (open: boolean) => void

  // Sidebar
  isSidebarOpen: boolean
  setSidebarOpen: (open: boolean) => void

  // Modal
  modalContent: React.ReactNode | null
  openModal: (content: React.ReactNode) => void
  closeModal: () => void
}

export const useAppStore = create<AppState>((set) => ({
  // Selected movie
  selectedMovie: null,
  setSelectedMovie: (movie) => set({ selectedMovie: movie }),

  // Search
  searchQuery: '',
  setSearchQuery: (query) => set({ searchQuery: query }),
  isSearchOpen: false,
  setIsSearchOpen: (open) => set({ isSearchOpen: open }),

  // Sidebar
  isSidebarOpen: false,
  setSidebarOpen: (open) => set({ isSidebarOpen: open }),

  // Modal
  modalContent: null,
  openModal: (content) => set({ modalContent: content }),
  closeModal: () => set({ modalContent: null }),
}))
