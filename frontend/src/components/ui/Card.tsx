import React from 'react'
import { cn } from '@/lib/utils'

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  title?: string
  subtitle?: string
}

export function Card({ className, title, subtitle, children, ...props }: CardProps) {
  return (
    <div
      className={cn(
        'rounded-lg border bg-[hsl(var(--card))] text-[hsl(var(--card-foreground))] p-4',
        className
      )}
      {...props}
    >
      {title && (
        <div className="mb-3">
          <h3 className="text-sm font-semibold">{title}</h3>
          {subtitle && <p className="text-xs text-[hsl(var(--muted-foreground))]">{subtitle}</p>}
        </div>
      )}
      {children}
    </div>
  )
}

export function StatCard({
  label,
  value,
  change,
  positive,
}: {
  label: string
  value: string
  change?: string
  positive?: boolean
}) {
  return (
    <Card>
      <p className="text-xs text-[hsl(var(--muted-foreground))] mb-1">{label}</p>
      <p className="text-lg font-bold">{value}</p>
      {change && (
        <p className={cn('text-xs mt-1', positive ? 'text-green-500' : 'text-red-500')}>
          {change}
        </p>
      )}
    </Card>
  )
}
