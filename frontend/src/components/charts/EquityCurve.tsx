import { useEffect, useRef } from 'react'
import { createChart, IChartApi, ISeriesApi, LineSeriesPartialOptions } from 'lightweight-charts'
import { Card } from '@/components/ui/Card'

interface EquityCurveProps {
  data: { time: string; value: number }[]
  height?: number
}

export function EquityCurve({ data, height = 300 }: EquityCurveProps) {
  const chartRef = useRef<HTMLDivElement>(null)
  const chartInstance = useRef<IChartApi | null>(null)
  const seriesRef = useRef<ISeriesApi<'Line'> | null>(null)

  useEffect(() => {
    if (!chartRef.current) return
    const chart = createChart(chartRef.current, {
      height,
      layout: {
        background: { color: '#1a1a1a' },
        textColor: '#888',
      },
      grid: {
        vertLines: { color: '#2a2a2a' },
        horzLines: { color: '#2a2a2a' },
      },
      crosshair: {
        mode: 0,
      },
      rightPriceScale: {
        borderColor: '#333',
      },
      timeScale: {
        borderColor: '#333',
      },
    })

    const series = chart.addLineSeries({
      color: '#22c55e',
      lineWidth: 2,
    } as LineSeriesPartialOptions)

    chartInstance.current = chart
    seriesRef.current = series

    return () => {
      chart.remove()
    }
  }, [height])

  useEffect(() => {
    if (seriesRef.current && data.length > 0) {
      seriesRef.current.setData(data)
      chartInstance.current?.timeScale().fitContent()
    }
  }, [data])

  return (
    <Card title="Equity Curve">
      <div ref={chartRef} />
    </Card>
  )
}
