import { Card } from '@/components/ui/Card'
import { cn } from '@/lib/utils'

interface MonthlyHeatmapProps {
  data: Record<string, number>
}

export function MonthlyHeatmap({ data }: MonthlyHeatmapProps) {
  const maxValue = Math.max(...Object.values(data).map(Math.abs), 1)

  return (
    <Card title="Monthly Returns">
      <div className="grid grid-cols-6 gap-1">
        {Object.entries(data).map(([month, value]) => {
          const intensity = Math.abs(value) / maxValue
          return (
            <div
              key={month}
              className={cn(
                'p-2 text-xs rounded text-center',
                value >= 0
                  ? `bg-green-${Math.round(intensity * 9) * 100 || 500}`
                  : `bg-red-${Math.round(intensity * 9) * 100 || 500}`
              )}
              title={`${month}: ${value.toFixed(2)}%`}
            >
              <div className="font-medium">{month}</div>
              <div>{value >= 0 ? '+' : ''}{value.toFixed(1)}%</div>
            </div>
          )
        })}
      </div>
    </Card>
  )
}
