export interface Candle {
  pair: string
  timeframe: string
  ts: string
  open: number
  high: number
  low: number
  close: number
  volume: number
}

export interface Signal {
  id: string
  pair: string
  signal_type: 'long_entry' | 'long_exit'
  price: number
  rsi_value: number
  ma_value: number
  confidence: number
  acted_upon: boolean
  created_at: string
}

export interface Position {
  id: string
  pair: string
  side: string
  entry_price: number
  exit_price: number | null
  amount: number
  stop_loss: number | null
  take_profit: number | null
  pnl_realized: number | null
  pnl_unrealized: number | null
  status: string
  is_paper: boolean
  opened_at: string
  closed_at: string | null
}

export interface Order {
  id: string
  pair: string
  side: string
  type: string
  status: string
  amount: number
  price: number | null
  avg_fill_price: number | null
  filled_amount: number | null
  commission: number | null
  is_paper: boolean
  created_at: string
}

export interface BacktestConfig {
  pairs: string[]
  timeframe: string
  start_date: string
  end_date: string
  initial_capital: number
  commission: number
  slippage_pct: number
  wfa_enabled: boolean
  wfa_n_windows: number
  wfa_is_ratio: number
  wfa_oos_ratio: number
  monte_carlo_enabled: boolean
  monte_carlo_iterations: number
  optimization_enabled: boolean
  param_grid: Record<string, number[]> | null
}

export interface BacktestMetrics {
  total_return: number
  cagr: number
  sharpe_ratio: number
  sortino_ratio: number
  max_drawdown: number
  calmar_ratio: number
  recovery_factor: number
  win_rate: number
  profit_factor: number
  avg_win_loss: number
  expectancy: number
  total_trades: number
  avg_trade_duration_hours: number
}

export interface StrategyConfig {
  name: string
  timeframe: string
  ma_period: number
  rsi_period: number
  rsi_entry: number
  rsi_exit: number
  require_above_ma: boolean
  min_volume_usdt: number
  blacklist: string[]
  entry_type: string
  exit_type: string
}

export interface RiskConfig {
  max_portfolio_risk_pct: number
  max_position_risk_pct: number
  stop_loss_pct: number
  max_open_positions: number
  max_daily_loss_pct: number
  max_drawdown_pct: number
  leverage: number
  min_risk_reward: number
}

export interface BotStatus {
  status: 'RUNNING' | 'PAUSED' | 'STOPPED' | 'PAPER'
  mode: 'live' | 'paper'
  portfolio_value: number
  daily_pnl: number
  open_positions: number
  active_signals: number
  circuit_breakers: string[]
}
