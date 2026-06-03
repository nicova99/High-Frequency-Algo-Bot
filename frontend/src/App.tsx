import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { Toaster } from 'sonner'
import { Layout } from '@/components/Layout'
import Overview from '@/pages/Overview'
import BacktestPage from '@/pages/Backtest'
import LiveTrading from '@/pages/LiveTrading'
import AnalyticsPage from '@/pages/Analytics'
import ConfigPage from '@/pages/Config'
import LogsPage from '@/pages/Logs'
import PairsPage from '@/pages/Pairs'
import PositionsPage from '@/pages/Positions'

export default function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Overview />} />
          <Route path="/backtest" element={<BacktestPage />} />
          <Route path="/live" element={<LiveTrading />} />
          <Route path="/positions" element={<PositionsPage />} />
          <Route path="/analytics" element={<AnalyticsPage />} />
          <Route path="/pairs" element={<PairsPage />} />
          <Route path="/config" element={<ConfigPage />} />
          <Route path="/logs" element={<LogsPage />} />
        </Routes>
      </Layout>
      <Toaster position="bottom-right" theme="dark" />
    </BrowserRouter>
  )
}
