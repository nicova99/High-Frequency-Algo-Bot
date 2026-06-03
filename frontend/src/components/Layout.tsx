import React from 'react'
import { NavLink } from 'react-router-dom'
import { cn } from '@/lib/utils'

const navItems = [
  { path: '/', label: 'Overview', icon: '📊' },
  { path: '/backtest', label: 'Backtest', icon: '🔬' },
  { path: '/live', label: 'Live Trading', icon: '📈' },
  { path: '/positions', label: 'Positions', icon: '💼' },
  { path: '/analytics', label: 'Analytics', icon: '📉' },
  { path: '/pairs', label: 'Pairs', icon: '🪙' },
  { path: '/config', label: 'Config', icon: '⚙️' },
  { path: '/logs', label: 'Logs', icon: '📋' },
]

export function Layout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex h-screen">
      <nav className="w-56 border-r border-[hsl(var(--border))] bg-[hsl(var(--card))] p-4 flex flex-col">
        <div className="mb-6">
          <h1 className="text-lg font-bold text-green-500">AlgoBot</h1>
          <p className="text-xs text-[hsl(var(--muted-foreground))]">Mean Reversion Bot</p>
        </div>
        <div className="space-y-1 flex-1">
          {navItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === '/'}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 px-3 py-2 rounded-md text-sm transition-colors',
                  isActive
                    ? 'bg-[hsl(var(--primary))]/20 text-green-500 font-medium'
                    : 'text-[hsl(var(--muted-foreground))] hover:bg-[hsl(var(--secondary))] hover:text-[hsl(var(--foreground))]'
                )
              }
            >
              <span>{item.icon}</span>
              <span>{item.label}</span>
            </NavLink>
          ))}
        </div>
        <div className="pt-4 border-t border-[hsl(var(--border))] text-xs text-[hsl(var(--muted-foreground))]">
          v1.0.0 • Paper Mode
        </div>
      </nav>
      <main className="flex-1 overflow-y-auto p-6">{children}</main>
    </div>
  )
}
