import { useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api } from '@/api/client'
import { useBotStore } from '@/stores/botStore'
import { Card, StatCard } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { PositionsTable } from '@/components/tables/PositionsTable'
import { formatCurrency, formatPercent, formatTimestamp } from '@/lib/utils'

export default function Overview() {
  const { status, positions, signals, setStatus, setPositions, setSignals } = useBotStore()

  const { data: health } = useQuery({ queryKey: ['health'], queryFn: api.health })
  const { data: posData } = useQuery({ queryKey: ['positions'], queryFn: api.trading.positions })
  const { data: sigData } = useQuery({ queryKey: ['signals'], queryFn: () => api.strategy.signals() })

  useEffect(() => {
    if (posData) setPositions(posData)
  }, [posData, setPositions])

  useEffect(() => {
    if (sigData) setSignals(sigData)
  }, [sigData, setSignals])

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold">Overview</h2>
          <p className="text-sm text-[hsl(var(--muted-foreground))]">
            {health?.version && `v${health.version} • ${health.status}`}
          </p>
        </div>
        <div className="flex gap-2">
          <Badge variant={status.status === 'PAPER' ? 'warning' : status.status === 'RUNNING' ? 'success' : 'danger'}>
            {status.status}
          </Badge>
          <Button variant="primary" size="sm">START</Button>
          <Button variant="destructive" size="sm">STOP</Button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          label="Portfolio Value"
          value={formatCurrency(status.portfolio_value)}
          change={formatPercent(status.daily_pnl)}
          positive={status.daily_pnl >= 0}
        />
        <StatCard
          label="Daily PnL"
          value={formatCurrency(status.daily_pnl)}
          change={formatPercent(status.daily_pnl)}
          positive={status.daily_pnl >= 0}
        />
        <StatCard
          label="Open Positions"
          value={String(status.open_positions)}
          change={`${positions.filter(p => p.status === 'open').length} active`}
        />
        <StatCard
          label="Active Signals"
          value={String(signals.filter(s => !s.acted_upon).length)}
          change="pending"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <Card title="Recent Signals" className="lg:col-span-1">
          <div className="space-y-2 max-h-80 overflow-y-auto">
            {signals.slice(0, 10).map((s) => (
              <div key={s.id} className="flex items-center justify-between text-xs p-2 rounded bg-[hsl(var(--muted))]/50">
                <div>
                  <span className="font-medium">{s.pair}</span>
                  <span className="ml-2 text-[hsl(var(--muted-foreground))]">
                    {s.signal_type}
                  </span>
                </div>
                <div className="text-right">
                  <div>{formatCurrency(s.price)}</div>
                  <div className="text-[hsl(var(--muted-foreground))]">
                    RSI: {s.rsi_value.toFixed(1)}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </Card>

        <Card title="Activity Feed" className="lg:col-span-2">
          <div className="space-y-1 max-h-80 overflow-y-auto text-xs">
            {signals.map((s) => (
              <div key={s.id} className="flex gap-2 p-1.5 rounded hover:bg-[hsl(var(--muted))]/50">
                <span className="text-[hsl(var(--muted-foreground))] shrink-0">
                  {formatTimestamp(s.created_at)}
                </span>
                <span className={s.signal_type === 'long_entry' ? 'text-green-500' : 'text-yellow-500'}>
                  {s.signal_type === 'long_entry' ? '🟢' : '🟡'} {s.signal_type}
                </span>
                <span className="text-[hsl(var(--muted-foreground))]">{s.pair}</span>
              </div>
            ))}
          </div>
        </Card>
      </div>

      <Card title="Open Positions">
        <PositionsTable positions={positions.filter((p) => p.status === 'open')} />
      </Card>
    </div>
  )
}
