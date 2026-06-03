import { Card } from '@/components/ui/Card'
import { EquityCurve } from '@/components/charts/EquityCurve'
import { MonthlyHeatmap } from '@/components/charts/MonthlyHeatmap'
import { DataTable } from '@/components/tables/DataTable'
import { formatCurrency, formatPercent, formatNumber } from '@/lib/utils'

const metrics = [
  { label: 'Total Return', value: '+156.3%', positive: true },
  { label: 'CAGR', value: '+42.1%', positive: true },
  { label: 'Sharpe Ratio', value: '1.87', positive: true },
  { label: 'Sortino Ratio', value: '2.45', positive: true },
  { label: 'Max Drawdown', value: '-12.4%', positive: false },
  { label: 'Calmar Ratio', value: '3.39', positive: true },
  { label: 'Win Rate', value: '62.5%', positive: true },
  { label: 'Profit Factor', value: '2.34', positive: true },
]

const pairPerformance = [
  { pair: 'BTC/USDT', trades: 42, pnl: 5230, winRate: '64%' },
  { pair: 'ETH/USDT', trades: 38, pnl: 3410, winRate: '61%' },
  { pair: 'SOL/USDT', trades: 25, pnl: 1890, winRate: '68%' },
  { pair: 'DOGE/USDT', trades: 18, pnl: -230, winRate: '44%' },
]

export default function AnalyticsPage() {
  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Analytics</h2>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {metrics.map((m) => (
          <Card key={m.label}>
            <p className="text-xs text-[hsl(var(--muted-foreground))]">{m.label}</p>
            <p className={`text-lg font-bold ${m.positive ? 'text-green-500' : 'text-red-500'}`}>
              {m.value}
            </p>
          </Card>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <EquityCurve data={[]} />
        <MonthlyHeatmap data={{}} />
      </div>

      <Card title="Pair Performance">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-[hsl(var(--border))]">
              <th className="text-left py-3 px-4 text-[hsl(var(--muted-foreground))]">Pair</th>
              <th className="text-right py-3 px-4 text-[hsl(var(--muted-foreground))]">Trades</th>
              <th className="text-right py-3 px-4 text-[hsl(var(--muted-foreground))]">PnL</th>
              <th className="text-right py-3 px-4 text-[hsl(var(--muted-foreground))]">Win Rate</th>
            </tr>
          </thead>
          <tbody>
            {pairPerformance.map((p) => (
              <tr key={p.pair} className="border-b border-[hsl(var(--border))] hover:bg-[hsl(var(--muted))]/50">
                <td className="py-3 px-4 font-medium">{p.pair}</td>
                <td className="py-3 px-4 text-right">{p.trades}</td>
                <td className={`py-3 px-4 text-right ${p.pnl >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                  {formatCurrency(p.pnl)}
                </td>
                <td className="py-3 px-4 text-right">{p.winRate}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <Card title="Hourly Distribution">
          <div className="space-y-1 text-xs">
            {Array.from({ length: 24 }, (_, i) => (
              <div key={i} className="flex justify-between py-0.5">
                <span className="text-[hsl(var(--muted-foreground))]">{String(i).padStart(2, '0')}:00</span>
                <span>{'█'.repeat(Math.floor(Math.random() * 8))}</span>
              </div>
            ))}
          </div>
        </Card>

        <Card title="Trade Duration">
          <p className="text-2xl font-bold">4.2h</p>
          <p className="text-xs text-[hsl(var(--muted-foreground))]">Average trade duration</p>
        </Card>

        <Card title="Win/Loss Streak">
          <p className="text-2xl font-bold text-green-500">7</p>
          <p className="text-xs text-[hsl(var(--muted-foreground))]">Max consecutive wins</p>
          <p className="text-2xl font-bold text-red-500 mt-2">3</p>
          <p className="text-xs text-[hsl(var(--muted-foreground))]">Max consecutive losses</p>
        </Card>
      </div>
    </div>
  )
}
