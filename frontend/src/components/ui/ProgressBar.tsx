import { cn } from '@/lib/utils'

interface ProgressBarProps {
  value: number
  max?: number
  className?: string
  showLabel?: boolean
}

export function ProgressBar({ value, max = 100, className, showLabel = true }: ProgressBarProps) {
  const pct = Math.min((value / max) * 100, 100)
  return (
    <div className="space-y-1">
      {showLabel && (
        <div className="flex justify-between text-xs text-[hsl(var(--muted-foreground))]">
          <span>Progress</span>
          <span>{pct.toFixed(0)}%</span>
        </div>
      )}
      <div className={cn('h-2 rounded-full bg-[hsl(var(--muted))]', className)}>
        <div
          className="h-full rounded-full bg-[hsl(var(--primary))] transition-all duration-300"
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  )
}
