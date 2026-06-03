import { create } from 'zustand'
import type { BotStatus, Position, Signal, Order } from '@/types'

interface BotStore {
  status: BotStatus
  positions: Position[]
  signals: Signal[]
  orders: Order[]
  setStatus: (status: Partial<BotStatus>) => void
  setPositions: (positions: Position[]) => void
  setSignals: (signals: Signal[]) => void
  setOrders: (orders: Order[]) => void
  addSignal: (signal: Signal) => void
  addOrder: (order: Order) => void
  updatePosition: (id: string, updates: Partial<Position>) => void
}

export const useBotStore = create<BotStore>((set) => ({
  status: {
    status: 'PAPER',
    mode: 'paper',
    portfolio_value: 10000,
    daily_pnl: 0,
    open_positions: 0,
    active_signals: 0,
    circuit_breakers: [],
  },
  positions: [],
  signals: [],
  orders: [],

  setStatus: (status) =>
    set((state) => ({ status: { ...state.status, ...status } })),

  setPositions: (positions) => set({ positions }),

  setSignals: (signals) => set({ signals }),

  setOrders: (orders) => set({ orders }),

  addSignal: (signal) =>
    set((state) => ({ signals: [signal, ...state.signals].slice(0, 200) })),

  addOrder: (order) =>
    set((state) => ({ orders: [order, ...state.orders].slice(0, 200) })),

  updatePosition: (id, updates) =>
    set((state) => ({
      positions: state.positions.map((p) =>
        p.id === id ? { ...p, ...updates } : p
      ),
    })),
}))
