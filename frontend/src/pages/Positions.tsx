import { useQuery } from '@tanstack/react-query'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { DataTable } from '@/components/tables/DataTable'
import { api } from '@/api/client'
import { useBotStore } from '@/stores/botStore'
import { formatCurrency, formatPercent, formatTimestamp } from '@/lib/utils'
import type { Position } from '@/types'
import { useEffect } from 'react'

export default function PositionsPage() {
  const { positions, setPositions } = useBotStore()
  const { data } = useQuery({ queryKey: ['positions'], queryFn: api.trading.positions })

  useEffect(() => {
    if (data) setPositions(data)
  }, [data, setPositions])

  const columns = [
    {
      header: 'Pair',
      accessor: (p: Position) => p.pair,
    },
    {
      header: 'Side',
      accessor: (p: Position) => (
        <Badge variant={p.side === 'long' ? 'success' : 'danger'}>{p.side}</Badge>
      ),
    },
    {
      header: 'Entry',
      accessor: (p: Position) => formatCurrency(p.entry_price),
    },
    {
      header: 'Exit',
      accessor: (p: Position) => (p.exit_price ? formatCurrency(p.exit_price) : '-'),
    },
    {
      header: 'Amount',
      accessor: (p: Position) => p.amount.toFixed(4),
    },
    {
      header: 'PnL Realized',
      accessor: (p: Position) => {
        const pnl = p.pnl_realized ?? 0
        return <span className={pnl >= 0 ? 'text-green-500' : 'text-red-500'}>{formatCurrency(pnl)}</span>
      },
    },
    {
      header: 'Status',
      accessor: (p: Position) => (
        <Badge variant={p.status === 'open' ? 'success' : 'default'}>{p.status}</Badge>
      ),
    },
    {
      header: 'Opened',
      accessor: (p: Position) => formatTimestamp(p.opened_at),
    },
    {
      header: 'Paper',
      accessor: (p: Position) => (p.is_paper ? '📄' : '🔴'),
    },
    {
      header: 'Actions',
      accessor: (p: Position) =>
        p.status === 'open' ? (
          <Button variant="destructive" size="sm">Close</Button>
        ) : null,
    },
  ]

  const summary = {
    total: positions.length,
    open: positions.filter((p) => p.status === 'open').length,
    closed: positions.filter((p) => p.status === 'closed').length,
    totalPnl: positions.reduce((sum, p) => sum + (p.pnl_realized || 0), 0),
  }

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Positions</h2>

      <div className="grid grid-cols-4 gap-4">
        <Card>
          <p className="text-xs text-[hsl(var(--muted-foreground))]">Total Positions</p>
          <p className="text-lg font-bold">{summary.total}</p>
        </Card>
        <Card>
          <p className="text-xs text-[hsl(var(--muted-foreground))]">Open</p>
          <p className="text-lg font-bold text-green-500">{summary.open}</p>
        </Card>
        <Card>
          <p className="text-xs text-[hsl(var(--muted-foreground))]">Closed</p>
          <p className="text-lg font-bold">{summary.closed}</p>
        </Card>
        <Card>
          <p className="text-xs text-[hsl(var(--muted-foreground))]">Total Realized PnL</p>
          <p className={`text-lg font-bold ${summary.totalPnl >= 0 ? 'text-green-500' : 'text-red-500'}`}>
            {formatCurrency(summary.totalPnl)}
          </p>
        </Card>
      </div>

      <Card title="All Positions">
        <DataTable
          columns={columns}
          data={positions}
          keyExtractor={(p) => p.id}
          emptyMessage="No positions yet"
        />
      </Card>
    </div>
  )
}
