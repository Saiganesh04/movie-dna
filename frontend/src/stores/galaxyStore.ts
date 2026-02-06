import { create } from 'zustand'
import type { GalaxyFilters, GalaxyPoint } from '../types'

interface GalaxyState {
  // Filters
  filters: GalaxyFilters
  setFilters: (filters: Partial<GalaxyFilters>) => void
  clearFilters: () => void

  // View state
  zoom: number
  setZoom: (zoom: number) => void
  panX: number
  panY: number
  setPan: (x: number, y: number) => void

  // Selection
  selectedNode: GalaxyPoint | null
  setSelectedNode: (node: GalaxyPoint | null) => void
  hoveredNode: GalaxyPoint | null
  setHoveredNode: (node: GalaxyPoint | null) => void

  // Display options
  showEdges: boolean
  setShowEdges: (show: boolean) => void
  edgeThreshold: number
  setEdgeThreshold: (threshold: number) => void

  // Genre visibility
  hiddenGenres: Set<string>
  toggleGenre: (genre: string) => void
  showAllGenres: () => void
}

export const useGalaxyStore = create<GalaxyState>((set) => ({
  // Filters
  filters: {},
  setFilters: (newFilters) =>
    set((state) => ({ filters: { ...state.filters, ...newFilters } })),
  clearFilters: () => set({ filters: {} }),

  // View state
  zoom: 1,
  setZoom: (zoom) => set({ zoom }),
  panX: 0,
  panY: 0,
  setPan: (panX, panY) => set({ panX, panY }),

  // Selection
  selectedNode: null,
  setSelectedNode: (node) => set({ selectedNode: node }),
  hoveredNode: null,
  setHoveredNode: (node) => set({ hoveredNode: node }),

  // Display options
  showEdges: true,
  setShowEdges: (show) => set({ showEdges: show }),
  edgeThreshold: 0.92,
  setEdgeThreshold: (threshold) => set({ edgeThreshold: threshold }),

  // Genre visibility
  hiddenGenres: new Set(),
  toggleGenre: (genre) =>
    set((state) => {
      const newHidden = new Set(state.hiddenGenres)
      if (newHidden.has(genre)) {
        newHidden.delete(genre)
      } else {
        newHidden.add(genre)
      }
      return { hiddenGenres: newHidden }
    }),
  showAllGenres: () => set({ hiddenGenres: new Set() }),
}))
