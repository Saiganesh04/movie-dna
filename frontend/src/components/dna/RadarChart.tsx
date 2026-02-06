import { useRef, useEffect, useMemo } from 'react'
import * as d3 from 'd3'
import { DNA_DIMENSIONS, DNA_DIMENSION_INFO } from '../../utils/dna'
import { getDNAColor, colorWithAlpha } from '../../utils/colors'

interface RadarChartProps {
  data: Record<string, number>
  compareData?: Record<string, number>
  size?: number
  color?: string
  compareColor?: string
  showLabels?: boolean
  showValues?: boolean
  animated?: boolean
}

export default function RadarChart({
  data,
  compareData,
  size = 300,
  color = '#6366f1',
  compareColor = '#ec4899',
  showLabels = true,
  showValues = false,
  animated = true,
}: RadarChartProps) {
  const svgRef = useRef<SVGSVGElement>(null)

  const dimensions = useMemo(() => DNA_DIMENSIONS, [])
  const numAxes = dimensions.length
  const angleSlice = (Math.PI * 2) / numAxes
  const radius = (size - 80) / 2
  const center = size / 2

  // Levels for the grid
  const levels = [20, 40, 60, 80, 100]

  useEffect(() => {
    if (!svgRef.current) return

    const svg = d3.select(svgRef.current)
    svg.selectAll('*').remove()

    const g = svg
      .append('g')
      .attr('transform', `translate(${center}, ${center})`)

    // Draw grid circles
    levels.forEach((level) => {
      g.append('circle')
        .attr('r', (radius * level) / 100)
        .attr('fill', 'none')
        .attr('stroke', 'rgba(255, 255, 255, 0.06)')
        .attr('stroke-width', 1)
    })

    // Draw axis lines
    dimensions.forEach((_, i) => {
      const angle = angleSlice * i - Math.PI / 2
      const x = Math.cos(angle) * radius
      const y = Math.sin(angle) * radius

      g.append('line')
        .attr('x1', 0)
        .attr('y1', 0)
        .attr('x2', x)
        .attr('y2', y)
        .attr('stroke', 'rgba(255, 255, 255, 0.08)')
        .attr('stroke-width', 1)
    })

    // Function to create polygon path
    const createPolygonPath = (values: Record<string, number>) => {
      const points = dimensions.map((dim, i) => {
        const value = values[dim] || 0
        const angle = angleSlice * i - Math.PI / 2
        const r = (radius * value) / 100
        return [Math.cos(angle) * r, Math.sin(angle) * r]
      })
      return points.map((p) => p.join(',')).join(' ')
    }

    // Draw compare data polygon (if provided)
    if (compareData) {
      const comparePath = createPolygonPath(compareData)

      g.append('polygon')
        .attr('points', comparePath)
        .attr('fill', colorWithAlpha(compareColor, 0.15))
        .attr('stroke', compareColor)
        .attr('stroke-width', 2)
        .attr('opacity', animated ? 0 : 1)
        .transition()
        .duration(animated ? 500 : 0)
        .delay(animated ? 300 : 0)
        .attr('opacity', 1)

      // Compare data points
      dimensions.forEach((dim, i) => {
        const value = compareData[dim] || 0
        const angle = angleSlice * i - Math.PI / 2
        const r = (radius * value) / 100
        const x = Math.cos(angle) * r
        const y = Math.sin(angle) * r

        g.append('circle')
          .attr('cx', x)
          .attr('cy', y)
          .attr('r', 3)
          .attr('fill', compareColor)
          .attr('opacity', animated ? 0 : 1)
          .transition()
          .duration(animated ? 500 : 0)
          .delay(animated ? 300 : 0)
          .attr('opacity', 1)
      })
    }

    // Draw main data polygon
    const mainPath = createPolygonPath(data)

    g.append('polygon')
      .attr('points', animated ? '0,0 '.repeat(numAxes) : mainPath)
      .attr('fill', colorWithAlpha(color, 0.2))
      .attr('stroke', color)
      .attr('stroke-width', 2)
      .transition()
      .duration(animated ? 500 : 0)
      .attr('points', mainPath)

    // Data points
    dimensions.forEach((dim, i) => {
      const value = data[dim] || 0
      const angle = angleSlice * i - Math.PI / 2
      const r = (radius * value) / 100
      const x = Math.cos(angle) * r
      const y = Math.sin(angle) * r

      g.append('circle')
        .attr('cx', animated ? 0 : x)
        .attr('cy', animated ? 0 : y)
        .attr('r', 4)
        .attr('fill', color)
        .transition()
        .duration(animated ? 500 : 0)
        .attr('cx', x)
        .attr('cy', y)
    })

    // Draw labels
    if (showLabels) {
      dimensions.forEach((dim, i) => {
        const info = DNA_DIMENSION_INFO[dim]
        const angle = angleSlice * i - Math.PI / 2
        const labelRadius = radius + 25
        const x = Math.cos(angle) * labelRadius
        const y = Math.sin(angle) * labelRadius

        // Adjust text anchor based on position
        let textAnchor: string = 'middle'
        if (x < -10) textAnchor = 'end'
        else if (x > 10) textAnchor = 'start'

        g.append('text')
          .attr('x', x)
          .attr('y', y)
          .attr('text-anchor', textAnchor)
          .attr('dominant-baseline', 'middle')
          .attr('fill', '#94929a')
          .attr('font-size', '10px')
          .attr('font-family', 'JetBrains Mono, monospace')
          .text(info.label.toUpperCase())
      })
    }

    // Show values on hover (optional)
    if (showValues) {
      dimensions.forEach((dim, i) => {
        const value = data[dim] || 0
        const angle = angleSlice * i - Math.PI / 2
        const r = (radius * value) / 100
        const x = Math.cos(angle) * r
        const y = Math.sin(angle) * r

        g.append('text')
          .attr('x', x)
          .attr('y', y - 10)
          .attr('text-anchor', 'middle')
          .attr('fill', '#f0eee6')
          .attr('font-size', '10px')
          .attr('font-family', 'JetBrains Mono, monospace')
          .text(Math.round(value))
      })
    }
  }, [data, compareData, size, color, compareColor, showLabels, showValues, animated])

  return (
    <svg
      ref={svgRef}
      width={size}
      height={size}
      className="overflow-visible"
    />
  )
}
