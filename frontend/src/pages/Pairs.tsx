import { Card } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { formatCurrency, formatPercent } from '@/lib/utils'

const monitoredPairs = [
  { symbol: 'BTC/USDT:USDT', exchange: 'binance', active: true, price: 52340, change24h: 2.3, volume24h: 28_500_000_000 },
  { symbol: 'ETH/USDT:USDT', exchange: 'binance', active: true, price: 3120, change24h: -1.2, volume24h: 15_200_000_000 },
  { symbol: 'SOL/USDT:USDT', exchange: 'binance', active: true, price: 142.5, change24h: 5.6, volume24h: 4_800_000_000 },
  { symbol: 'DOGE/USDT:USDT', exchange: 'binance', active: false, price: 0.12, change24h: -3.4, volume24h: 1_200_000_000 },
  { symbol: 'LINK/USDT:USDT', exchange: 'bybit', active: false, price: 18.7, change24h: 1.1, volume24h: 890_000_000 },
]

export default function PairsPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">Monitored Pairs</h2>
        <Button variant="primary" size="sm">+ Add Pair</Button>
      </div>

      <Card>
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-[hsl(var(--border))]">
              <th className="text-left py-3 px-4 text-[hsl(var(--muted-foreground))]">Symbol</th>
              <th className="text-left py-3 px-4 text-[hsl(var(--muted-foreground))]">Exchange</th>
              <th className="text-right py-3 px-4 text-[hsl(var(--muted-foreground))]">Price</th>
              <th className="text-right py-3 px-4 text-[hsl(var(--muted-foreground))]">24h Change</th>
              <th className="text-right py-3 px-4 text-[hsl(var(--muted-foreground))]">24h Volume</th>
              <th className="text-center py-3 px-4 text-[hsl(var(--muted-foreground))]">Status</th>
              <th className="text-right py-3 px-4 text-[hsl(var(--muted-foreground))]">Actions</th>
            </tr>
          </thead>
          <tbody>
            {monitoredPairs.map((pair) => (
              <tr key={pair.symbol} className="border-b border-[hsl(var(--border))] hover:bg-[hsl(var(--muted))]/50">
                <td className="py-3 px-4 font-medium">{pair.symbol}</td>
                <td className="py-3 px-4 text-[hsl(var(--muted-foreground))]">{pair.exchange}</td>
                <td className="py-3 px-4 text-right">{formatCurrency(pair.price)}</td>
                <td className={`py-3 px-4 text-right ${pair.change24h >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                  {formatPercent(pair.change24h)}
                </td>
                <td className="py-3 px-4 text-right text-[hsl(var(--muted-foreground))]">
                  ${(pair.volume24h / 1e9).toFixed(1)}B
                </td>
                <td className="py-3 px-4 text-center">
                  <Badge variant={pair.active ? 'success' : 'default'}>
                    {pair.active ? 'Active' : 'Inactive'}
                  </Badge>
                </td>
                <td className="py-3 px-4 text-right">
                  <Button variant="ghost" size="sm">Toggle</Button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </div>
  )
}
