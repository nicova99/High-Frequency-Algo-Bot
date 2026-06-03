import { DataTable } from './DataTable'
import { Badge } from '@/components/ui/Badge'
import { formatCurrency, formatPercent } from '@/lib/utils'
import type { Position } from '@/types'

interface PositionsTableProps {
  positions: Position[]
}

export function PositionsTable({ positions }: PositionsTableProps) {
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
      header: 'Amount',
      accessor: (p: Position) => p.amount.toFixed(4),
    },
    {
      header: 'PnL',
      accessor: (p: Position) => {
        const pnl = p.pnl_unrealized ?? 0
        return (
          <span className={pnl >= 0 ? 'text-green-500' : 'text-red-500'}>
            {formatCurrency(pnl)}
          </span>
        )
      },
    },
    {
      header: 'Status',
      accessor: (p: Position) => (
        <Badge variant={p.status === 'open' ? 'success' : 'default'}>{p.status}</Badge>
      ),
    },
    {
      header: 'Paper',
      accessor: (p: Position) => (p.is_paper ? '📄' : '🔴'),
    },
  ]

  return (
    <DataTable
      columns={columns}
      data={positions}
      keyExtractor={(p) => p.id}
      emptyMessage="No positions"
    />
  )
}
