import { create } from 'zustand'
import type { StrategyConfig, RiskConfig } from '@/types'

interface ConfigStore {
  strategy: StrategyConfig | null
  risk: RiskConfig | null
  strategyOpen: boolean
  riskOpen: boolean
  setStrategy: (config: StrategyConfig) => void
  setRisk: (config: RiskConfig) => void
  setStrategyOpen: (open: boolean) => void
  setRiskOpen: (open: boolean) => void
}

export const useConfigStore = create<ConfigStore>((set) => ({
  strategy: null,
  risk: null,
  strategyOpen: false,
  riskOpen: false,

  setStrategy: (config) => set({ strategy: config }),
  setRisk: (config) => set({ risk: config }),
  setStrategyOpen: (open) => set({ strategyOpen: open }),
  setRiskOpen: (open) => set({ riskOpen: open }),
}))
