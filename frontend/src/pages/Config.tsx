import { Card } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { Select } from '@/components/ui/Select'
import { Toggle } from '@/components/ui/Toggle'
import { Button } from '@/components/ui/Button'

export default function ConfigPage() {
  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Configuration</h2>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card title="Exchange Connection">
          <div className="space-y-4">
            <Select
              label="Exchange"
              value="binance"
              options={[
                { value: 'binance', label: 'Binance' },
                { value: 'bybit', label: 'Bybit' },
              ]}
            />
            <Input label="API Key" type="password" placeholder="Enter API key" />
            <Input label="API Secret" type="password" placeholder="Enter API secret" />
            <Toggle label="Use Testnet" checked={true} onChange={() => {}} />
            <Button variant="secondary" size="sm">Test Connection</Button>
          </div>
        </Card>

        <Card title="Strategy Parameters">
          <div className="space-y-4">
            <Input label="MA Period" type="number" defaultValue={50} />
            <Input label="RSI Period" type="number" defaultValue={2} />
            <Input label="RSI Entry Threshold" type="number" defaultValue={30} />
            <Input label="RSI Exit Threshold" type="number" defaultValue={65} />
            <Toggle label="Require Above MA" checked={true} onChange={() => {}} />
            <Input label="Min Volume (USDT 24h)" type="number" defaultValue={1000000} />
          </div>
        </Card>

        <Card title="Risk Management">
          <div className="space-y-4">
            <Input label="Max Portfolio Risk %" type="number" defaultValue={2.0} />
            <Input label="Max Position Risk %" type="number" defaultValue={0.5} />
            <Input label="Stop Loss %" type="number" defaultValue={2.0} />
            <Input label="Max Open Positions" type="number" defaultValue={10} />
            <Input label="Max Daily Loss %" type="number" defaultValue={5.0} />
            <Input label="Max Drawdown %" type="number" defaultValue={15.0} />
            <Input label="Leverage" type="number" defaultValue={1} />
            <Input label="Min Risk/Reward" type="number" defaultValue={1.5} />
          </div>
        </Card>

        <Card title="Notifications">
          <div className="space-y-4">
            <Input label="Telegram Bot Token" type="password" placeholder="Enter bot token" />
            <Input label="Telegram Chat ID" placeholder="Enter chat ID" />
            <div className="space-y-2">
              <Toggle label="New Signals" checked={true} onChange={() => {}} />
              <Toggle label="Order Executed" checked={true} onChange={() => {}} />
              <Toggle label="Stop Loss Hit" checked={true} onChange={() => {}} />
              <Toggle label="Circuit Breaker" checked={true} onChange={() => {}} />
              <Toggle label="Connection Errors" checked={true} onChange={() => {}} />
            </div>
          </div>
        </Card>

        <Card title="System">
          <div className="space-y-4">
            <Toggle label="Paper Mode" checked={true} onChange={() => {}} />
            <Select
              label="Default Timeframe"
              value="15m"
              options={[
                { value: '5m', label: '5m' },
                { value: '15m', label: '15m' },
                { value: '1h', label: '1h' },
              ]}
            />
            <Input label="Signal Interval (minutes)" type="number" defaultValue={15} />
            <Button className="w-full">Save All Settings</Button>
          </div>
        </Card>
      </div>
    </div>
  )
}
