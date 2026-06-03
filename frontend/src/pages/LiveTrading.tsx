import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api } from '@/api/client'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Select } from '@/components/ui/Select'
import { PriceChart } from '@/components/charts/PriceChart'
import { PositionsTable } from '@/components/tables/PositionsTable'
import { useBotStore } from '@/stores/botStore'
import { formatCurrency, formatPercent } from '@/lib/utils'

const pairs = [
  { value: 'BTC/USDT:USDT', label: 'BTC/USDT' },
  { value: 'ETH/USDT:USDT', label: 'ETH/USDT' },
  { value: 'SOL/USDT:USDT', label: 'SOL/USDT' },
  { value: 'DOGE/USDT:USDT', label: 'DOGE/USDT' },
]

export default function LiveTrading() {
  const [selectedPair, setSelectedPair] = useState('BTC/USDT:USDT')
  const { positions, status, setStatus } = useBotStore()

  const { data: posData } = useQuery({ queryKey: ['positions'], queryFn: api.trading.positions })
  const { data: candles } = useQuery({
    queryKey: ['ohlcv', selectedPair],
    queryFn: () => api.data.ohlcv(selectedPair),
    refetchInterval: 60000,
  })

  const openPositions = positions.filter((p) => p.status === 'open')

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">Live Trading</h2>
        <div className="flex gap-2 items-center">
          <Badge variant={status.mode === 'paper' ? 'warning' : 'danger'}>
            {status.mode.toUpperCase()}
          </Badge>
          <Button variant="outline" size="sm">
            Switch to {status.mode === 'paper' ? 'LIVE' : 'PAPER'}
          </Button>
          <Button variant="destructive" size="sm">
            Emergency Stop
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
        <Select
          label="Select Pair"
          value={selectedPair}
          onChange={(e) => setSelectedPair(e.target.value)}
          options={pairs}
        />
        <Card>
          <p className="text-xs text-[hsl(var(--muted-foreground))]">Current Price</p>
          <p className="text-lg font-bold">{formatCurrency(50000)}</p>
        </Card>
        <Card>
          <p className="text-xs text-[hsl(var(--muted-foreground))]">MA50</p>
          <p className="text-lg font-bold text-green-500">{formatCurrency(48500)}</p>
        </Card>
        <Card>
          <p className="text-xs text-[hsl(var(--muted-foreground))]">RSI(2)</p>
          <p className="text-lg font-bold text-yellow-500">32.5</p>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2">
          <PriceChart candles={candles || []} />
        </div>
        <Card title="Open Positions">
          <div className="space-y-3">
            {openPositions.length === 0 ? (
              <p className="text-sm text-[hsl(var(--muted-foreground))]">No open positions</p>
            ) : (
              openPositions.map((pos) => (
                <div key={pos.id} className="p-2 rounded bg-[hsl(var(--muted))]/50 text-xs space-y-1">
                  <div className="flex justify-between font-medium">
                    <span>{pos.pair}</span>
                    <Badge variant="success">LONG</Badge>
                  </div>
                  <div className="flex justify-between text-[hsl(var(--muted-foreground))]">
                    <span>Entry: {formatCurrency(pos.entry_price)}</span>
                    <span>Size: {pos.amount.toFixed(4)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>PnL:</span>
                    <span className={pos.pnl_unrealized && pos.pnl_unrealized >= 0 ? 'text-green-500' : 'text-red-500'}>
                      {formatCurrency(pos.pnl_unrealized || 0)}
                    </span>
                  </div>
                  <Button variant="destructive" size="sm" className="w-full mt-1">
                    Close Position
                  </Button>
                </div>
              ))
            )}
          </div>
        </Card>
      </div>

      <Card title="All Positions">
        <PositionsTable positions={positions} />
      </Card>
    </div>
  )
}
