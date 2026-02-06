import { useRef, useEffect, useState, useCallback } from 'react'
import * as d3 from 'd3'
import type { GalaxyPoint, GalaxyEdge } from '../../types'
import { getGenreColor, colorWithAlpha } from '../../utils/colors'
import { useGalaxyStore } from '../../stores/galaxyStore'

interface GalaxyCanvasProps {
  nodes: GalaxyPoint[]
  edges: GalaxyEdge[]
  width: number
  height: number
  onNodeClick?: (node: GalaxyPoint) => void
  onNodeHover?: (node: GalaxyPoint | null) => void
}

export default function GalaxyCanvas({
  nodes,
  edges,
  width,
  height,
  onNodeClick,
  onNodeHover,
}: GalaxyCanvasProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const [transform, setTransform] = useState(d3.zoomIdentity)
  const { showEdges, hiddenGenres, setSelectedNode, setHoveredNode } = useGalaxyStore()

  // Build node lookup for edges
  const nodeMap = new Map(nodes.map((n) => [n.id, n]))

  // Filter nodes by hidden genres
  const visibleNodes = nodes.filter(
    (n) => !n.genre || !hiddenGenres.has(n.genre)
  )
  const visibleNodeIds = new Set(visibleNodes.map((n) => n.id))
  const visibleEdges = edges.filter(
    (e) => visibleNodeIds.has(e.source) && visibleNodeIds.has(e.target)
  )

  const draw = useCallback(
    (ctx: CanvasRenderingContext2D, t: d3.ZoomTransform) => {
      ctx.save()
      ctx.clearRect(0, 0, width, height)

      // Background
      ctx.fillStyle = '#08080f'
      ctx.fillRect(0, 0, width, height)

      // Draw stars
      ctx.fillStyle = 'rgba(255, 255, 255, 0.2)'
      for (let i = 0; i < 200; i++) {
        const x = (Math.sin(i * 1234.5678) * 0.5 + 0.5) * width
        const y = (Math.cos(i * 8765.4321) * 0.5 + 0.5) * height
        const size = Math.random() * 1.5 + 0.5
        ctx.beginPath()
        ctx.arc(x, y, size, 0, Math.PI * 2)
        ctx.fill()
      }

      ctx.translate(t.x, t.y)
      ctx.scale(t.k, t.k)

      // Draw edges
      if (showEdges) {
        ctx.strokeStyle = 'rgba(99, 102, 241, 0.15)'
        ctx.lineWidth = 1 / t.k

        visibleEdges.forEach((edge) => {
          const source = nodeMap.get(edge.source)
          const target = nodeMap.get(edge.target)
          if (source && target) {
            ctx.beginPath()
            ctx.moveTo(source.x, source.y)
            ctx.lineTo(target.x, target.y)
            ctx.stroke()
          }
        })
      }

      // Draw nodes
      visibleNodes.forEach((node) => {
        const color = getGenreColor(node.genre || 'Unknown')
        const size = node.node_size * (1 / Math.sqrt(t.k))

        // Glow
        const gradient = ctx.createRadialGradient(
          node.x,
          node.y,
          0,
          node.x,
          node.y,
          size * 2
        )
        gradient.addColorStop(0, colorWithAlpha(color, 0.3))
        gradient.addColorStop(1, 'transparent')
        ctx.fillStyle = gradient
        ctx.beginPath()
        ctx.arc(node.x, node.y, size * 2, 0, Math.PI * 2)
        ctx.fill()

        // Node
        ctx.fillStyle = color
        ctx.beginPath()
        ctx.arc(node.x, node.y, size, 0, Math.PI * 2)
        ctx.fill()

        // Border
        ctx.strokeStyle = 'rgba(255, 255, 255, 0.3)'
        ctx.lineWidth = 1 / t.k
        ctx.stroke()
      })

      ctx.restore()
    },
    [nodes, edges, width, height, showEdges, visibleNodes, visibleEdges, nodeMap]
  )

  // Find node at position
  const findNodeAtPosition = useCallback(
    (x: number, y: number, t: d3.ZoomTransform): GalaxyPoint | null => {
      const transformedX = (x - t.x) / t.k
      const transformedY = (y - t.y) / t.k

      for (let i = visibleNodes.length - 1; i >= 0; i--) {
        const node = visibleNodes[i]
        const size = node.node_size * 2
        const dx = node.x - transformedX
        const dy = node.y - transformedY
        if (dx * dx + dy * dy < size * size) {
          return node
        }
      }
      return null
    },
    [visibleNodes]
  )

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return

    const ctx = canvas.getContext('2d')
    if (!ctx) return

    // Set up high DPI
    const dpr = window.devicePixelRatio || 1
    canvas.width = width * dpr
    canvas.height = height * dpr
    canvas.style.width = `${width}px`
    canvas.style.height = `${height}px`
    ctx.scale(dpr, dpr)

    // Set up zoom
    const zoom = d3
      .zoom<HTMLCanvasElement, unknown>()
      .scaleExtent([0.1, 10])
      .on('zoom', (event) => {
        setTransform(event.transform)
      })

    d3.select(canvas).call(zoom as any)

    // Mouse events
    canvas.onmousemove = (event) => {
      const rect = canvas.getBoundingClientRect()
      const x = event.clientX - rect.left
      const y = event.clientY - rect.top
      const node = findNodeAtPosition(x, y, transform)

      canvas.style.cursor = node ? 'pointer' : 'grab'

      if (onNodeHover) onNodeHover(node)
      setHoveredNode(node)
    }

    canvas.onclick = (event) => {
      const rect = canvas.getBoundingClientRect()
      const x = event.clientX - rect.left
      const y = event.clientY - rect.top
      const node = findNodeAtPosition(x, y, transform)

      if (node) {
        if (onNodeClick) onNodeClick(node)
        setSelectedNode(node)
      }
    }

    return () => {
      canvas.onmousemove = null
      canvas.onclick = null
    }
  }, [width, height, transform, findNodeAtPosition, onNodeClick, onNodeHover])

  // Render
  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return

    const ctx = canvas.getContext('2d')
    if (!ctx) return

    draw(ctx, transform)
  }, [draw, transform])

  return (
    <canvas
      ref={canvasRef}
      className="block"
      style={{ width, height }}
    />
  )
}
