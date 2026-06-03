export class WebSocketClient {
  private ws: WebSocket | null = null
  private handlers: Map<string, Set<(data: any) => void>> = new Map()
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null

  connect(channel = 'global') {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = window.location.host
    const url = `${protocol}//${host}/ws/${channel}`

    this.ws = new WebSocket(url)

    this.ws.onopen = () => {
      console.log(`WebSocket connected to ${channel}`)
    }

    this.ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        const type = data.type || 'message'
        const handlers = this.handlers.get(type)
        if (handlers) {
          handlers.forEach((handler) => handler(data))
        }
      } catch (e) {
        console.error('WebSocket message parse error:', e)
      }
    }

    this.ws.onclose = () => {
      console.log('WebSocket disconnected, reconnecting in 5s...')
      this.reconnectTimer = setTimeout(() => this.connect(channel), 5000)
    }

    this.ws.onerror = (err) => {
      console.error('WebSocket error:', err)
    }
  }

  on(type: string, handler: (data: any) => void) {
    if (!this.handlers.has(type)) {
      this.handlers.set(type, new Set())
    }
    this.handlers.get(type)!.add(handler)
  }

  off(type: string, handler: (data: any) => void) {
    this.handlers.get(type)?.delete(handler)
  }

  send(data: any) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data))
    }
  }

  disconnect() {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
    }
    this.ws?.close()
    this.ws = null
  }
}

export const wsClient = new WebSocketClient()
