import { useState } from 'react'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Select } from '@/components/ui/Select'
import { Toggle } from '@/components/ui/Toggle'
import { ProgressBar } from '@/components/ui/ProgressBar'
import { EquityCurve } from '@/components/charts/EquityCurve'
import { MonthlyHeatmap } from '@/components/charts/MonthlyHeatmap'
import { api } from '@/api/client'
import { formatPercent, formatCurrency, formatNumber } from '@/lib/utils'
import type { BacktestConfig, BacktestMetrics } from '@/types'

const defaultConfig: BacktestConfig = {
  pairs: ['BTC/USDT:USDT', 'ETH/USDT:USDT'],
  timeframe: '15m',
  start_date: '2022-01-01',
  end_date: '2025-12-31',
  initial_capital: 10000,
  commission: 0.0004,
  slippage_pct: 0.001,
  wfa_enabled: false,
  wfa_n_windows: 12,
  wfa_is_ratio: 0.7,
  wfa_oos_ratio: 0.3,
  monte_carlo_enabled: false,
  monte_carlo_iterations: 1000,
  optimization_enabled: false,
  param_grid: null,
}

export default function BacktestPage() {
  const [config, setConfig] = useState<BacktestConfig>(defaultConfig)
  const [running, setRunning] = useState(false)
  const [progress, setProgress] = useState(0)
  const [result, setResult] = useState<{ metrics?: BacktestMetrics; trades?: any[] } | null>(null)

  const updateConfig = <K extends keyof BacktestConfig>(key: K, value: BacktestConfig[K]) => {
    setConfig((prev) => ({ ...prev, [key]: value }))
  }

  const runBacktest = async () => {
    setRunning(true)
    setProgress(0)
    setResult(null)
    try {
      const res = await api.backtest.run(config)
      setProgress(100)
      setResult(res)
    } catch (err) {
      console.error('Backtest failed:', err)
    } finally {
      setRunning(false)
    }
  }

  const metrics = result?.metrics

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Backtesting Engine</h2>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card title="Configuration" className="lg:col-span-1">
          <div className="space-y-4">
            <Input
              label="Pairs (comma separated)"
              value={config.pairs.join(', ')}
              onChange={(e) => updateConfig('pairs', e.target.value.split(',').map((s) => s.trim()))}
            />
            <Select
              label="Timeframe"
              value={config.timeframe}
              onChange={(e) => updateConfig('timeframe', e.target.value)}
              options={[
                { value: '1m', label: '1m' },
                { value: '5m', label: '5m' },
                { value: '15m', label: '15m' },
                { value: '1h', label: '1h' },
                { value: '4h', label: '4h' },
                { value: '1d', label: '1d' },
              ]}
            />
            <Input
              label="Start Date"
              type="date"
              value={config.start_date}
              onChange={(e) => updateConfig('start_date', e.target.value)}
            />
            <Input
              label="End Date"
              type="date"
              value={config.end_date}
              onChange={(e) => updateConfig('end_date', e.target.value)}
            />
            <Input
              label="Initial Capital (USDT)"
              type="number"
              value={config.initial_capital}
              onChange={(e) => updateConfig('initial_capital', Number(e.target.value))}
            />
            <Input
              label="Commission %"
              type="number"
              value={config.commission * 100}
              onChange={(e) => updateConfig('commission', Number(e.target.value) / 100)}
            />
            <Input
              label="Slippage %"
              type="number"
              value={config.slippage_pct * 100}
              onChange={(e) => updateConfig('slippage_pct', Number(e.target.value) / 100)}
            />

            <Toggle
              label="Walk-Forward Analysis"
              checked={config.wfa_enabled}
              onChange={(v) => updateConfig('wfa_enabled', v)}
            />
            <Toggle
              label="Monte Carlo Simulation"
              checked={config.monte_carlo_enabled}
              onChange={(v) => updateConfig('monte_carlo_enabled', v)}
            />
            <Toggle
              label="Parameter Optimization"
              checked={config.optimization_enabled}
              onChange={(v) => updateConfig('optimization_enabled', v)}
            />

            <Button onClick={runBacktest} loading={running} className="w-full">
              {running ? 'Running...' : 'Run Backtest'}
            </Button>
          </div>
        </Card>

        <div className="lg:col-span-2 space-y-4">
          {running && <ProgressBar value={progress} />}

          {metrics && (
            <>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                <Card>
                  <p className="text-xs text-[hsl(var(--muted-foreground))]">Total Return</p>
                  <p className="text-lg font-bold">{formatPercent(metrics.total_return)}</p>
                </Card>
                <Card>
                  <p className="text-xs text-[hsl(var(--muted-foreground))]">Sharpe Ratio</p>
                  <p className="text-lg font-bold">{formatNumber(metrics.sharpe_ratio)}</p>
                </Card>
                <Card>
                  <p className="text-xs text-[hsl(var(--muted-foreground))]">Max Drawdown</p>
                  <p className="text-lg font-bold text-red-500">{formatPercent(metrics.max_drawdown)}</p>
                </Card>
                <Card>
                  <p className="text-xs text-[hsl(var(--muted-foreground))]">Win Rate</p>
                  <p className="text-lg font-bold">{formatPercent(metrics.win_rate * 100)}</p>
                </Card>
                <Card>
                  <p className="text-xs text-[hsl(var(--muted-foreground))]">Profit Factor</p>
                  <p className="text-lg font-bold">{formatNumber(metrics.profit_factor)}</p>
                </Card>
                <Card>
                  <p className="text-xs text-[hsl(var(--muted-foreground))]">CAGR</p>
                  <p className="text-lg font-bold">{formatPercent(metrics.cagr)}</p>
                </Card>
                <Card>
                  <p className="text-xs text-[hsl(var(--muted-foreground))]">Sortino</p>
                  <p className="text-lg font-bold">{formatNumber(metrics.sortino_ratio)}</p>
                </Card>
                <Card>
                  <p className="text-xs text-[hsl(var(--muted-foreground))]">Total Trades</p>
                  <p className="text-lg font-bold">{metrics.total_trades}</p>
                </Card>
              </div>

              <EquityCurve data={result?.trades?.map((t: any, i: number) => ({
                time: String(i),
                value: (t.pnl || 0) + config.initial_capital,
              })) || []} />

              <MonthlyHeatmap data={{}} />
            </>
          )}

          {!metrics && !running && (
            <Card>
              <div className="text-center py-12 text-[hsl(var(--muted-foreground))]">
                <p className="text-lg mb-2">Configure and run a backtest</p>
                <p className="text-sm">Adjust parameters on the left and click "Run Backtest"</p>
              </div>
            </Card>
          )}
        </div>
      </div>
    </div>
  )
}
