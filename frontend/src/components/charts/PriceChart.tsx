import { useEffect, useRef } from 'react'
import {
  createChart,
  IChartApi,
  ISeriesApi,
  CandlestickSeriesPartialOptions,
} from 'lightweight-charts'
import { Card } from '@/components/ui/Card'
import type { Candle } from '@/types'

interface PriceChartProps {
  candles: Candle[]
  height?: number
}

export function PriceChart({ candles, height = 400 }: PriceChartProps) {
  const chartRef = useRef<HTMLDivElement>(null)
  const chartInstance = useRef<IChartApi | null>(null)
  const seriesRef = useRef<ISeriesApi<'Candlestick'> | null>(null)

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
      timeScale: {
        borderColor: '#333',
        timeVisible: true,
      },
      rightPriceScale: {
        borderColor: '#333',
      },
    })

    const series = chart.addCandlestickSeries({
      upColor: '#22c55e',
      downColor: '#ef4444',
      borderDownColor: '#ef4444',
      borderUpColor: '#22c55e',
      wickDownColor: '#ef4444',
      wickUpColor: '#22c55e',
    } as CandlestickSeriesPartialOptions)

    chartInstance.current = chart
    seriesRef.current = series

    return () => {
      chart.remove()
    }
  }, [height])

  useEffect(() => {
    if (seriesRef.current && candles.length > 0) {
      const data = candles.map((c) => ({
        time: Math.floor(new Date(c.ts).getTime() / 1000) as any,
        open: c.open,
        high: c.high,
        low: c.low,
        close: c.close,
      }))
      seriesRef.current.setData(data)
      chartInstance.current?.timeScale().fitContent()
    }
  }, [candles])

  return (
    <Card title="Price Chart">
      <div ref={chartRef} />
    </Card>
  )
}
