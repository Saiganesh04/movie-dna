import { useRef, useEffect } from 'react'
import * as d3 from 'd3'

interface ArcChartProps {
  data: number[]
  compareData?: number[]
  width?: number
  height?: number
  color?: string
  compareColor?: string
  showLabels?: boolean
  animated?: boolean
}

const ARC_LABELS = [
  'Open',
  'Setup',
  'Incite',
  'Rise',
  'Pinch 1',
  'Mid',
  'Pinch 2',
  'Escal',
  'Crisis',
  'Climax',
  'Fall',
  'End',
]

export default function ArcChart({
  data,
  compareData,
  width = 600,
  height = 200,
  color = '#6366f1',
  compareColor = '#ec4899',
  showLabels = true,
  animated = true,
}: ArcChartProps) {
  const svgRef = useRef<SVGSVGElement>(null)

  const margin = { top: 20, right: 20, bottom: 30, left: 40 }
  const innerWidth = width - margin.left - margin.right
  const innerHeight = height - margin.top - margin.bottom

  useEffect(() => {
    if (!svgRef.current || !data || data.length === 0) return

    const svg = d3.select(svgRef.current)
    svg.selectAll('*').remove()

    const g = svg
      .append('g')
      .attr('transform', `translate(${margin.left}, ${margin.top})`)

    // Scales
    const xScale = d3
      .scaleLinear()
      .domain([0, data.length - 1])
      .range([0, innerWidth])

    const yScale = d3.scaleLinear().domain([0, 100]).range([innerHeight, 0])

    // Area generator
    const area = d3
      .area<number>()
      .x((_, i) => xScale(i))
      .y0(innerHeight)
      .y1((d) => yScale(d))
      .curve(d3.curveCatmullRom.alpha(0.5))

    // Line generator
    const line = d3
      .line<number>()
      .x((_, i) => xScale(i))
      .y((d) => yScale(d))
      .curve(d3.curveCatmullRom.alpha(0.5))

    // Grid lines
    const yTicks = [0, 25, 50, 75, 100]
    yTicks.forEach((tick) => {
      g.append('line')
        .attr('x1', 0)
        .attr('x2', innerWidth)
        .attr('y1', yScale(tick))
        .attr('y2', yScale(tick))
        .attr('stroke', 'rgba(255, 255, 255, 0.06)')
        .attr('stroke-dasharray', '4,4')
    })

    // Draw compare area (if provided)
    if (compareData && compareData.length > 0) {
      // Gradient for compare
      const compareGradient = svg
        .append('defs')
        .append('linearGradient')
        .attr('id', 'compare-gradient')
        .attr('x1', '0%')
        .attr('y1', '0%')
        .attr('x2', '0%')
        .attr('y2', '100%')

      compareGradient
        .append('stop')
        .attr('offset', '0%')
        .attr('stop-color', compareColor)
        .attr('stop-opacity', 0.3)

      compareGradient
        .append('stop')
        .attr('offset', '100%')
        .attr('stop-color', compareColor)
        .attr('stop-opacity', 0)

      g.append('path')
        .datum(compareData)
        .attr('fill', 'url(#compare-gradient)')
        .attr('d', area)
        .attr('opacity', animated ? 0 : 1)
        .transition()
        .duration(animated ? 800 : 0)
        .delay(animated ? 300 : 0)
        .attr('opacity', 1)

      g.append('path')
        .datum(compareData)
        .attr('fill', 'none')
        .attr('stroke', compareColor)
        .attr('stroke-width', 2)
        .attr('d', line)
        .attr('stroke-dasharray', function () {
          return this.getTotalLength()
        })
        .attr('stroke-dashoffset', function () {
          return animated ? this.getTotalLength() : 0
        })
        .transition()
        .duration(animated ? 800 : 0)
        .delay(animated ? 300 : 0)
        .attr('stroke-dashoffset', 0)
    }

    // Gradient for main area
    const gradient = svg
      .append('defs')
      .append('linearGradient')
      .attr('id', 'area-gradient')
      .attr('x1', '0%')
      .attr('y1', '0%')
      .attr('x2', '0%')
      .attr('y2', '100%')

    gradient
      .append('stop')
      .attr('offset', '0%')
      .attr('stop-color', color)
      .attr('stop-opacity', 0.4)

    gradient
      .append('stop')
      .attr('offset', '100%')
      .attr('stop-color', color)
      .attr('stop-opacity', 0)

    // Main area
    g.append('path')
      .datum(data)
      .attr('fill', 'url(#area-gradient)')
      .attr('d', area)
      .attr('opacity', animated ? 0 : 1)
      .transition()
      .duration(animated ? 800 : 0)
      .attr('opacity', 1)

    // Main line
    const mainPath = g
      .append('path')
      .datum(data)
      .attr('fill', 'none')
      .attr('stroke', color)
      .attr('stroke-width', 3)
      .attr('d', line)

    if (animated) {
      const pathLength = (mainPath.node() as SVGPathElement).getTotalLength()
      mainPath
        .attr('stroke-dasharray', pathLength)
        .attr('stroke-dashoffset', pathLength)
        .transition()
        .duration(800)
        .attr('stroke-dashoffset', 0)
    }

    // Data points
    data.forEach((d, i) => {
      g.append('circle')
        .attr('cx', xScale(i))
        .attr('cy', yScale(d))
        .attr('r', 4)
        .attr('fill', color)
        .attr('stroke', '#08080f')
        .attr('stroke-width', 2)
        .attr('opacity', animated ? 0 : 1)
        .transition()
        .duration(animated ? 400 : 0)
        .delay(animated ? i * 50 : 0)
        .attr('opacity', 1)
    })

    // X-axis labels
    if (showLabels) {
      ARC_LABELS.forEach((label, i) => {
        if (i < data.length) {
          g.append('text')
            .attr('x', xScale(i))
            .attr('y', innerHeight + 20)
            .attr('text-anchor', 'middle')
            .attr('fill', '#94929a')
            .attr('font-size', '9px')
            .attr('font-family', 'JetBrains Mono, monospace')
            .text(label)
        }
      })
    }

    // Y-axis label
    g.append('text')
      .attr('transform', 'rotate(-90)')
      .attr('x', -innerHeight / 2)
      .attr('y', -30)
      .attr('text-anchor', 'middle')
      .attr('fill', '#94929a')
      .attr('font-size', '10px')
      .text('Intensity')
  }, [data, compareData, width, height, color, compareColor, showLabels, animated])

  return (
    <svg
      ref={svgRef}
      width={width}
      height={height}
      className="overflow-visible"
    />
  )
}
