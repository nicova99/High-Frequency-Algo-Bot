const API_BASE = '/api'

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
    },
    ...options,
  })
  if (!res.ok) {
    throw new Error(`API Error: ${res.status} ${res.statusText}`)
  }
  return res.json()
}

export const api = {
  health: () => request<{ status: string; version: string }>('/health'),

  data: {
    pairs: () => request<any[]>('/data/pairs'),
    ohlcv: (pair: string, timeframe = '15m', limit = 1000) =>
      request<any[]>(`/data/ohlcv/${pair}?timeframe=${timeframe}&limit=${limit}`),
    status: () => request<any>('/data/status'),
    refresh: (pair: string, days = 30) =>
      request<any>(`/data/refresh/${pair}`, { method: 'POST', body: JSON.stringify({ days_back: days }) }),
  },

  strategy: {
    config: () => request<any>('/strategy/config'),
    updateConfig: (config: any) =>
      request<any>('/strategy/config', { method: 'PUT', body: JSON.stringify(config) }),
    signals: (limit = 100) => request<any[]>(`/strategy/signals?limit=${limit}`),
    activePairs: () => request<any>('/strategy/pairs/active'),
  },

  risk: {
    status: () => request<any>('/risk/status'),
    config: () => request<any>('/risk/config'),
    updateConfig: (config: any) =>
      request<any>('/risk/config', { method: 'PUT', body: JSON.stringify(config) }),
    circuitBreaker: (action: string) =>
      request<any>('/risk/circuit-breaker', { method: 'POST', body: JSON.stringify({ action }) }),
  },

  trading: {
    positions: () => request<any[]>('/positions'),
    orders: () => request<any[]>('/orders'),
    mode: () => request<any>('/trading/mode'),
    setMode: (mode: string) =>
      request<any>('/trading/mode', { method: 'POST', body: JSON.stringify({ mode }) }),
  },

  backtest: {
    run: (config: any) =>
      request<any>('/backtest/run', { method: 'POST', body: JSON.stringify(config) }),
    status: (jobId: string) => request<any>(`/backtest/status/${jobId}`),
    wfa: (config: any) =>
      request<any>('/backtest/wfa', { method: 'POST', body: JSON.stringify(config) }),
    montecarlo: (trades: any[], iterations = 1000) =>
      request<any>('/backtest/montecarlo', { method: 'POST', body: JSON.stringify({ trades, iterations }) }),
    optimize: (config: any) =>
      request<any>('/backtest/optimize', { method: 'POST', body: JSON.stringify(config) }),
  },

  analytics: {
    summary: () => request<any>('/analytics/summary'),
    equityCurve: () => request<any>('/analytics/equity-curve'),
    monthlyReturns: () => request<any>('/analytics/monthly-returns'),
    pairPerformance: (pair: string) => request<any>(`/analytics/pair/${pair}`),
  },

  config: {
    exchange: () => request<any>('/config/exchange'),
    updateExchange: (config: any) =>
      request<any>('/config/exchange', { method: 'PUT', body: JSON.stringify(config) }),
    testConnection: () =>
      request<any>('/config/exchange/test', { method: 'POST' }),
    notifications: () => request<any>('/config/notifications'),
    updateNotifications: (config: any) =>
      request<any>('/config/notifications', { method: 'PUT', body: JSON.stringify(config) }),
    system: () => request<any>('/config/system'),
    updateSystem: (config: any) =>
      request<any>('/config/system', { method: 'PUT', body: JSON.stringify(config) }),
  },

  logs: () => request<any>('/logs'),
}
