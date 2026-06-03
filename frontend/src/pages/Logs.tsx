import { useQuery } from '@tanstack/react-query'
import { Card } from '@/components/ui/Card'
import { api } from '@/api/client'

export default function LogsPage() {
  const { data: logData } = useQuery({
    queryKey: ['logs'],
    queryFn: api.logs,
    refetchInterval: 5000,
  })

  const logs: string[] = logData?.logs || []

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">System Logs</h2>

      <Card>
        <div className="bg-black rounded-lg p-4 font-mono text-xs h-[70vh] overflow-y-auto space-y-1">
          {logs.length === 0 ? (
            <p className="text-[hsl(var(--muted-foreground))]">No logs available</p>
          ) : (
            logs.map((line, i) => (
              <div key={i} className="text-green-400">
                {line}
              </div>
            ))
          )}
        </div>
      </Card>
    </div>
  )
}
