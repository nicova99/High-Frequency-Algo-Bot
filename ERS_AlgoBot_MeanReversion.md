# ERS — Especificación de Requerimientos del Sistema
## AlgoBot: Mean Reversion Multi-Par en Futuros Perpetuos Crypto

**Versión:** 1.0  
**Fecha:** Junio 2026  
**Clasificación:** Documento técnico interno  
**Estado:** Borrador inicial para revisión

---

## ÍNDICE

1. Introducción y Visión General
2. Objetivos del Sistema
3. Alcance
4. Stack Tecnológico
5. Arquitectura del Sistema
6. Módulos del Backend
7. Módulos del Frontend (Dashboard)
8. Motor de Backtesting
9. Motor de Trading Live
10. Gestión de Riesgo
11. Base de Datos
12. Seguridad
13. Infraestructura y Despliegue
14. APIs e Integraciones Externas
15. Requerimientos No Funcionales
16. Roadmap de Implementación
17. Glosario

---

## 1. INTRODUCCIÓN Y VISIÓN GENERAL

### 1.1 Descripción del Sistema

AlgoBot es un sistema de trading algorítmico automatizado diseñado para operar estrategias de **mean reversion con filtro de tendencia** en futuros perpetuos de criptomonedas. El sistema abarca el ciclo completo: desde la ingesta de datos históricos y backtesting riguroso, hasta la ejecución live en exchanges reales con monitoreo en tiempo real a través de un dashboard web.

### 1.2 Contexto y Motivación

Los mercados de futuros perpetuos crypto presentan ineficiencias de corto plazo explotables mediante estrategias cuantitativas. Específicamente, la combinación de:
- Filtro de tendencia macro (MA50) para evitar operar contra tendencias fuertes
- Señal de entrada de sobreventa a corto plazo (RSI-2 < 30)
- Gestión de riesgo rigurosa con stop loss y position sizing dinámico

...ha demostrado generar retornos ajustados al riesgo superiores en backtests sobre 500+ pares USDT de Binance y Bybit (referencia: SetupAlpha, 2025).

### 1.3 Filosofía de Diseño

- **Modularidad total**: cada componente es intercambiable sin afectar al resto
- **Backtesting primero**: ninguna estrategia se ejecuta en live sin pasar WFA completo
- **Transparencia**: toda decisión del bot queda logueada y auditable
- **Control humano**: el operador puede pausar, modificar o detener el bot en cualquier momento desde el dashboard
- **Coste cero de infraestructura**: el sistema puede correr en una máquina local o en un VPS económico

---

## 2. OBJETIVOS DEL SISTEMA

### 2.1 Objetivos Funcionales Primarios

| ID | Objetivo | Prioridad |
|----|----------|-----------|
| OBJ-01 | Ejecutar la estrategia mean reversion en múltiples pares simultáneamente | CRÍTICA |
| OBJ-02 | Proporcionar un motor de backtesting integrado con WFA | CRÍTICA |
| OBJ-03 | Ofrecer un dashboard web con monitoreo en tiempo real | ALTA |
| OBJ-04 | Gestionar el riesgo con position sizing dinámico y stop loss automático | CRÍTICA |
| OBJ-05 | Conectar con Binance y Bybit via API REST + WebSocket | ALTA |
| OBJ-06 | Generar reportes de performance con métricas cuantitativas avanzadas | ALTA |
| OBJ-07 | Permitir paper trading antes de ir live | ALTA |
| OBJ-08 | Alertas y notificaciones en tiempo real | MEDIA |

### 2.2 Objetivos No Funcionales

- Latencia de ejecución de órdenes < 200ms desde señal hasta envío al exchange
- Disponibilidad del sistema > 99.5% en horario operativo
- Capacidad de monitorear 200+ pares simultáneamente sin degradación
- Persistencia completa: ningún dato de trade se pierde ante reinicios

---

## 3. ALCANCE

### 3.1 Dentro del Alcance

- Motor de captura y almacenamiento de datos OHLCV en tiempo real
- Motor de backtesting con soporte para Walk-Forward Analysis (WFA)
- Motor de señales basado en indicadores técnicos configurables
- Motor de ejecución de órdenes con gestión de posiciones
- Motor de riesgo con límites configurables
- Dashboard web completo con gráficas, control y reportes
- Sistema de logging y auditoría completo
- Paper trading mode (simulación sin dinero real)
- Notificaciones via Telegram

### 3.2 Fuera del Alcance (v1.0)

- Trading en spot (solo futuros perpetuos)
- Estrategias de market making o HFT
- Soporte multi-cuenta
- App móvil nativa
- Trading en DEXes (solo CEX: Binance y Bybit)

---

## 4. STACK TECNOLÓGICO

### 4.1 Backend

| Capa | Tecnología | Versión | Justificación |
|------|------------|---------|---------------|
| Lenguaje principal | **Python** | 3.11+ | Ecosistema cuantitativo maduro, pandas/numpy/ta-lib |
| Framework API | **FastAPI** | 0.110+ | Async nativo, alto rendimiento, OpenAPI automático |
| Task Queue | **Celery** | 5.3+ | Tareas periódicas y procesamiento en background |
| Message Broker | **Redis** | 7.x | Broker para Celery, cache, pub/sub en tiempo real |
| WebSocket server | **FastAPI WebSockets** | — | Integrado en FastAPI, push de datos al frontend |
| Scheduler | **APScheduler** | 3.10+ | Jobs periódicos (fetch datos, recalcular señales) |
| Conexión exchanges | **ccxt** | 4.x | Abstracción unificada Binance + Bybit + 100 más |
| Análisis técnico | **pandas-ta** | 0.3+ | MA, RSI, Bollinger, ATR y 130+ indicadores |
| Backtesting | **vectorbt** | 0.26+ | Vectorizado, extremadamente rápido, WFA nativo |
| Validación datos | **pydantic** | 2.x | Validación de schemas y configuración |
| ORM | **SQLAlchemy** | 2.x | Async ORM, compatible con PostgreSQL y SQLite |
| Migraciones DB | **Alembic** | 1.13+ | Control de versiones del esquema de base de datos |
| Logging | **loguru** | 0.7+ | Logging estructurado con rotación automática |
| Tests | **pytest + pytest-asyncio** | — | Testing unitario e integración |
| Linting/Format | **ruff + black** | — | Calidad de código |

### 4.2 Frontend (Dashboard)

| Capa | Tecnología | Versión | Justificación |
|------|------------|---------|---------------|
| Framework UI | **React** | 18+ | Ecosistema rico, componentes reutilizables |
| Build tool | **Vite** | 5.x | Compilación ultrarrápida, HMR instantáneo |
| Lenguaje | **TypeScript** | 5.x | Tipado estático, menos bugs en runtime |
| State management | **Zustand** | 4.x | Ligero, simple, suficiente para este caso |
| Charts financieros | **TradingView Lightweight Charts** | 4.x | Charts de candelas profesionales, gratuito |
| Charts de métricas | **Recharts** | 2.x | Gráficas de equity curve, drawdown, etc. |
| UI Components | **shadcn/ui + Tailwind CSS** | — | Componentes accesibles y personalizables |
| WebSocket client | **native WebSocket API** | — | Conexión directa al backend para datos RT |
| HTTP client | **TanStack Query (React Query)** | 5.x | Cache, refetch, loading states automáticos |
| Router | **React Router** | 6.x | Navegación SPA |
| Notificaciones UI | **sonner** | — | Toast notifications elegantes |
| Tablas | **TanStack Table** | 8.x | Tablas virtualizadas para miles de trades |
| Formularios | **React Hook Form + Zod** | — | Formularios validados para configuración |
| Icons | **Lucide React** | — | Iconos consistentes y ligeros |

### 4.3 Base de Datos

| Componente | Tecnología | Justificación |
|------------|------------|---------------|
| Base de datos principal | **PostgreSQL 16** | Robustez, soporte JSON, consultas complejas |
| Cache / Pub-Sub | **Redis 7** | Datos en tiempo real, sesiones, cola de tareas |
| Series temporales (OHLCV) | **TimescaleDB** (extensión de PostgreSQL) | Optimizado para datos de mercado con timestamps |
| Alternativa ligera (dev) | **SQLite** | Para desarrollo local sin infraestructura |

### 4.4 Infraestructura

| Componente | Tecnología | Coste |
|------------|------------|-------|
| Servidor | PC propio / VPS mínimo 2 vCPU 4GB RAM | $0 - $5/mes |
| Containerización | **Docker + Docker Compose** | $0 |
| Reverse proxy | **Nginx** | $0 |
| Process manager | **Supervisor** o **systemd** | $0 |
| Monitoreo sistema | **Prometheus + Grafana** (opcional v2) | $0 |

---

## 5. ARQUITECTURA DEL SISTEMA

### 5.1 Diagrama de Componentes

```
┌─────────────────────────────────────────────────────────────┐
│                     DASHBOARD WEB (React)                    │
│  Charts │ Posiciones │ Backtester │ Config │ Logs │ Alertas  │
└─────────────────────┬───────────────────────────────────────┘
                      │ HTTP REST + WebSocket
┌─────────────────────▼───────────────────────────────────────┐
│                    API GATEWAY (FastAPI)                      │
│           Auth │ REST endpoints │ WS broker                  │
└──────┬──────────────┬──────────────────────┬────────────────┘
       │              │                      │
┌──────▼──────┐ ┌─────▼──────┐  ┌───────────▼──────────┐
│  BACKTEST   │ │  STRATEGY  │  │   EXECUTION ENGINE   │
│   ENGINE    │ │   ENGINE   │  │  Order Manager       │
│  vectorbt   │ │ MA50+RSI2  │  │  Position Tracker    │
│  WFA runner │ │ Señales    │  │  Risk Guard          │
└──────┬──────┘ └─────┬──────┘  └───────────┬──────────┘
       │              │                      │
┌──────▼──────────────▼──────────────────────▼──────────┐
│                    DATA LAYER                           │
│    Market Data Fetcher │ OHLCV Store │ Trade History   │
└──────────────────────┬──────────────────────────────────┘
                       │
         ┌─────────────┼─────────────┐
  ┌──────▼──────┐ ┌────▼────┐ ┌─────▼──────┐
  │  PostgreSQL │ │  Redis  │ │   ccxt     │
  │ TimescaleDB │ │  Cache  │ │  Binance   │
  └─────────────┘ └─────────┘ │  Bybit     │
                               └────────────┘
```

### 5.2 Flujo de Datos Principal

```
Exchange WebSocket
      │
      ▼
Data Fetcher (ccxt)
      │
      ▼ cada vela cerrada (15min)
OHLCV Store (TimescaleDB)
      │
      ▼
Strategy Engine (calcula MA50 + RSI2)
      │
      ▼ señal detectada
Signal Queue (Redis)
      │
      ▼
Risk Guard (valida position sizing, límites)
      │
      ▼ orden aprobada
Execution Engine (envía orden al exchange)
      │
      ▼
Trade Logger (PostgreSQL)
      │
      ▼
WebSocket Push → Dashboard
```

---

## 6. MÓDULOS DEL BACKEND

### 6.1 Módulo: Data Fetcher

**Responsabilidad:** Captura y almacenamiento de datos de mercado

**Subcomponentes:**

**HistoricalFetcher**
- Descarga datos OHLCV históricos via ccxt para todos los pares configurados
- Soporta timeframes: 1m, 5m, 15m, 1h, 4h, 1d
- Implementa backfill inteligente: solo descarga datos faltantes
- Rate limiting automático respetando límites del exchange
- Manejo de errores con retry exponencial (max 5 intentos)

**LiveFetcher**
- Conexión WebSocket persistente a Binance/Bybit
- Actualización de velas en tiempo real (tick by tick)
- Reconexión automática ante desconexiones
- Publicación de nuevas velas cerradas al canal Redis `candles:new`

**Endpoints relevantes:**
```
GET  /api/data/pairs          → lista de pares disponibles
GET  /api/data/ohlcv/{pair}   → datos históricos de un par
GET  /api/data/status         → estado de conexiones WebSocket
POST /api/data/refresh/{pair} → forzar actualización de un par
```

**Tablas DB:**
```sql
candles (
  pair        VARCHAR(20),
  timeframe   VARCHAR(5),
  timestamp   TIMESTAMPTZ,  -- índice TimescaleDB
  open        DECIMAL(20,8),
  high        DECIMAL(20,8),
  low         DECIMAL(20,8),
  close       DECIMAL(20,8),
  volume      DECIMAL(20,8),
  PRIMARY KEY (pair, timeframe, timestamp)
)
```

---

### 6.2 Módulo: Strategy Engine

**Responsabilidad:** Cálculo de indicadores y generación de señales de trading

**Configuración de estrategia (YAML):**
```yaml
strategy:
  name: "MeanReversion_MA50_RSI2"
  timeframe: "15m"
  indicators:
    ma_period: 50          # Media móvil de tendencia
    rsi_period: 2          # RSI ultra-corto
    rsi_entry: 30          # Umbral entrada long
    rsi_exit: 65           # Umbral salida long
  filters:
    require_above_ma: true # Solo long si precio > MA50
    min_volume_usdt: 1000000  # Volumen mínimo 24h
    blacklist: []          # Pares excluidos
  execution:
    entry_type: "market"   # market | limit
    exit_type: "market"
```

**Lógica de señales:**
```
SEÑAL LONG:
  Condición 1: close > MA(close, 50)  [filtro tendencia]
  Condición 2: RSI(close, 2) < 30     [sobreventa corto plazo]
  → Acción: BUY

SEÑAL EXIT:
  Condición 1: RSI(close, 2) > 65     [recuperación]
  O Condición 2: stop_loss activado
  → Acción: SELL
```

**Endpoints:**
```
GET  /api/strategy/config           → configuración activa
PUT  /api/strategy/config           → actualizar configuración
GET  /api/strategy/signals          → señales últimas 24h
GET  /api/strategy/signals/live     → señales en tiempo real (WS)
GET  /api/strategy/pairs/active     → pares monitoreados actualmente
```

---

### 6.3 Módulo: Risk Manager

**Responsabilidad:** Control de riesgo pre-ejecución y monitoreo continuo

**Parámetros configurables:**
```yaml
risk:
  max_portfolio_risk_pct: 2.0    # % máximo del portfolio en riesgo simultáneo
  max_position_risk_pct: 0.5     # % del portfolio por posición individual
  stop_loss_pct: 2.0             # Stop loss por defecto (% desde entrada)
  max_open_positions: 10         # Máximo de posiciones simultáneas
  max_daily_loss_pct: 5.0        # Circuit breaker diario
  max_drawdown_pct: 15.0         # Circuit breaker por drawdown
  leverage: 1                    # Apalancamiento (1 = sin apalancamiento)
  min_risk_reward: 1.5           # R:R mínimo para aprobar orden
```

**Validaciones pre-orden:**
1. ¿El portfolio está por encima del circuit breaker diario?
2. ¿El drawdown máximo está activado?
3. ¿Se alcanzó el límite de posiciones abiertas?
4. ¿El par ya tiene una posición abierta?
5. ¿El position size calculado supera el límite por posición?
6. ¿Hay liquidez suficiente en el exchange?

**Position Sizing (fórmula Kelly fraccionado):**
```python
# Basado en volatilidad ATR
atr = ATR(high, low, close, period=14)
risk_amount = portfolio_value * max_position_risk_pct / 100
stop_distance = entry_price * stop_loss_pct / 100
position_size = risk_amount / stop_distance

# Cap al % máximo del portfolio
max_size = portfolio_value * 0.20  # nunca más del 20% en un par
position_size = min(position_size, max_size)
```

**Circuit Breakers automáticos:**
- **Daily Loss Breaker:** detiene nuevas órdenes si pérdida diaria > X%
- **Drawdown Breaker:** pausa el bot si drawdown desde máximo > Y%
- **Volatility Breaker:** reduce tamaño de posición en mercados extremos (ATR > 3σ)
- **Connectivity Breaker:** cancela órdenes pendientes si se pierde conexión al exchange

**Endpoints:**
```
GET  /api/risk/status           → estado actual de todos los límites
GET  /api/risk/config           → configuración de riesgo
PUT  /api/risk/config           → actualizar parámetros
POST /api/risk/circuit-breaker  → activar/desactivar manualmente
GET  /api/risk/metrics          → métricas de riesgo en tiempo real
```

---

### 6.4 Módulo: Execution Engine

**Responsabilidad:** Gestión completa del ciclo de vida de órdenes

**Estados de una orden:**
```
PENDING → SUBMITTED → FILLED → CLOSED
                    → PARTIAL_FILL
                    → CANCELLED
                    → REJECTED
                    → ERROR
```

**Subcomponentes:**

**OrderManager**
- Envío de órdenes market y limit via ccxt
- Tracking de estado en tiempo real via WebSocket del exchange
- Cancelación automática de órdenes no ejecutadas tras timeout configurable
- Reconciliación periódica: compara posiciones locales vs exchange

**PositionTracker**
- Registro de todas las posiciones abiertas
- Cálculo de PnL no realizado en tiempo real
- Trigger de stops y take profits
- Trailing stop opcional

**PaperTradingEngine**
- Simula ejecución sin enviar órdenes reales al exchange
- Modela slippage realista basado en datos históricos de spread
- Modela comisiones según fee tier configurado
- Idéntica interfaz al motor real (intercambiables via flag)

**Endpoints:**
```
GET    /api/positions           → posiciones abiertas
GET    /api/positions/{id}      → detalle de una posición
DELETE /api/positions/{id}      → cerrar posición manualmente
GET    /api/orders              → historial de órdenes
GET    /api/orders/{id}         → detalle de una orden
DELETE /api/orders/{id}         → cancelar orden pendiente
POST   /api/trading/mode        → cambiar entre live/paper
GET    /api/trading/mode        → modo actual
```

**Tabla DB órdenes:**
```sql
orders (
  id              UUID PRIMARY KEY,
  pair            VARCHAR(20),
  exchange_id     VARCHAR(50),
  side            VARCHAR(4),    -- buy/sell
  type            VARCHAR(10),   -- market/limit
  status          VARCHAR(20),
  amount          DECIMAL(20,8),
  price           DECIMAL(20,8),
  filled_amount   DECIMAL(20,8),
  avg_fill_price  DECIMAL(20,8),
  commission      DECIMAL(20,8),
  commission_asset VARCHAR(10),
  signal_id       UUID,
  created_at      TIMESTAMPTZ,
  updated_at      TIMESTAMPTZ,
  closed_at       TIMESTAMPTZ
)
```

---

### 6.5 Módulo: Performance Analytics

**Responsabilidad:** Cálculo de métricas de performance para backtests y live

**Métricas calculadas:**

| Métrica | Descripción | Fórmula |
|---------|-------------|---------|
| Total Return | Retorno total del periodo | (equity_final / equity_inicial - 1) × 100 |
| CAGR | Retorno anualizado compuesto | (equity_final/equity_inicial)^(365/días) - 1 |
| Sharpe Ratio | Retorno ajustado por riesgo | (ret_mean - rf) / ret_std × √252 |
| Sortino Ratio | Sharpe solo con downside risk | ret_mean / downside_std × √252 |
| Max Drawdown | Caída máxima desde pico | max(peak - trough) / peak |
| Calmar Ratio | CAGR / Max Drawdown | CAGR / abs(max_drawdown) |
| Recovery Factor | Retorno total / Max Drawdown | total_return / abs(max_drawdown) |
| Win Rate | % operaciones ganadoras | wins / total_trades |
| Profit Factor | Ganancia bruta / Pérdida bruta | gross_profit / gross_loss |
| Avg Win/Loss | Ratio ganancia media / pérdida media | avg_win / abs(avg_loss) |
| Expectancy | Retorno esperado por trade | winrate × avg_win - lossrate × avg_loss |
| Total Trades | Número de operaciones | count(trades) |
| Avg Trade Duration | Duración media de posición | mean(close_time - open_time) |

**Endpoints:**
```
GET /api/analytics/summary          → métricas resumen del periodo
GET /api/analytics/equity-curve     → curva de equity punto a punto
GET /api/analytics/drawdown-chart   → gráfica de drawdown histórico
GET /api/analytics/monthly-returns  → retornos por mes (heatmap)
GET /api/analytics/trades           → lista paginada de todos los trades
GET /api/analytics/pair/{pair}      → performance por par individual
```

---

## 7. MOTOR DE BACKTESTING

### 7.1 Descripción General

El backtester es el componente más crítico del sistema. Permite validar la estrategia antes de arriesgar capital real, usando el proceso de Walk-Forward Analysis (WFA) descrito en la literatura cuantitativa.

### 7.2 Tipos de Backtest

**Simple Backtest**
- Ejecuta la estrategia sobre un rango de fechas fijo
- Resultado: métricas de performance completas + curva de equity
- Uso: validación rápida de una idea

**Walk-Forward Analysis (WFA)**
- Divide el histórico en N ventanas deslizantes
- Cada ventana: periodo de optimización (in-sample) + periodo de validación (out-of-sample)
- Agrega resultados de todos los periodos out-of-sample
- Resultado: métricas de robustez real (no overfitted)

```
Ventana 1: [Optimización: ene-jun] [Validación: jul-sep]
Ventana 2: [Optimización: abr-sep] [Validación: oct-dic]
Ventana 3: [Optimización: jul-dic] [Validación: ene-mar]
...
WFA Score = media(resultados out-of-sample de cada ventana)
```

**Monte Carlo Simulation**
- Aleatoriza el orden de los trades N veces (default: 1000 iteraciones)
- Genera distribución de posibles outcomes
- Calcula percentil 5% como "worst case realista"
- Identifica si el resultado depende de la secuencia de trades

**Parameter Optimization**
- Grid search o random search sobre espacio de parámetros
- Evita overfitting: penaliza resultados con alta sensibilidad paramétrica
- Genera heatmap de combinaciones MA_period × RSI_period

### 7.3 Configuración de Backtest

```json
{
  "backtest_config": {
    "pairs": ["BTC/USDT:USDT", "ETH/USDT:USDT"],
    "timeframe": "15m",
    "start_date": "2022-01-01",
    "end_date": "2025-12-31",
    "initial_capital": 10000,
    "commission": 0.0004,
    "slippage_pct": 0.001,
    "wfa": {
      "enabled": true,
      "n_windows": 12,
      "is_ratio": 0.7,
      "oos_ratio": 0.3
    },
    "monte_carlo": {
      "enabled": true,
      "iterations": 1000
    },
    "optimization": {
      "enabled": false,
      "param_grid": {
        "ma_period": [20, 30, 50, 100, 200],
        "rsi_period": [2, 3, 5],
        "rsi_entry": [20, 25, 30],
        "rsi_exit": [55, 60, 65, 70]
      }
    }
  }
}
```

### 7.4 Modelado de Costes Realistas

El backtester incluye todos los costes reales:
- **Comisión maker/taker:** configurable por exchange (Binance: 0.02%/0.04%, Bybit: 0.01%/0.06%)
- **Slippage:** modelado como porcentaje del precio de ejecución
- **Funding rate:** para posiciones largas en perpetuos (cobrado cada 8h)
- **Spread bid-ask:** aplicado en cada entrada y salida

### 7.5 Endpoints del Backtester

```
POST /api/backtest/run              → lanzar backtest (async, devuelve job_id)
GET  /api/backtest/status/{job_id}  → estado del job (progress %)
GET  /api/backtest/result/{job_id}  → resultado completo
GET  /api/backtest/history          → lista de backtests anteriores
GET  /api/backtest/compare          → comparar múltiples resultados
DELETE /api/backtest/{job_id}       → eliminar resultado
POST /api/backtest/wfa              → lanzar WFA completo
POST /api/backtest/montecarlo       → lanzar simulación Monte Carlo
POST /api/backtest/optimize         → lanzar optimización de parámetros
```

---

## 8. DASHBOARD FRONTEND

### 8.1 Estructura de Páginas

```
/                   → Overview (resumen general)
/backtest           → Motor de backtesting
/live               → Trading live
/positions          → Posiciones abiertas y cerradas
/analytics          → Analytics y métricas detalladas
/pairs              → Gestión de pares monitoreados
/config             → Configuración del sistema
/logs               → Logs y auditoría
```

### 8.2 Página: Overview (/)

**Widgets en tiempo real:**
- Portfolio value actual vs inicial (con % cambio)
- PnL del día, semana, mes
- Número de posiciones abiertas
- Señales activas pendientes de ejecución
- Estado del bot (RUNNING / PAUSED / STOPPED / PAPER)
- Circuit breakers activos
- Mini equity curve últimas 24h
- Feed de actividad reciente (últimos trades, señales)

**Controles de control global:**
- Botón START/STOP/PAUSE del bot
- Toggle LIVE ↔ PAPER mode (con confirmación)
- Emergency Stop (cierra todas las posiciones inmediatamente)

### 8.3 Página: Backtesting (/backtest)

**Panel de configuración:**
- Selector de pares (multi-select con búsqueda)
- Date range picker para periodo histórico
- Parámetros de estrategia con sliders (MA period, RSI thresholds)
- Toggle para WFA, Monte Carlo, Optimization
- Capital inicial y parámetros de riesgo

**Resultados (se muestran tras ejecución):**
- Tabla de métricas: Total Return, CAGR, Sharpe, Sortino, Max DD, Calmar, Win Rate, Profit Factor
- Gráfica equity curve (TradingView Lightweight Charts)
- Gráfica drawdown en el tiempo
- Heatmap de retornos mensuales (calendario de colores)
- Trade list paginada con filtros
- WFA: gráfica de resultados por ventana out-of-sample
- Monte Carlo: distribución de resultados (percentiles 5/25/50/75/95)
- Comparador: superponer múltiples backtests

**Barra de progreso** durante ejecución con tiempo estimado restante

### 8.4 Página: Live Trading (/live)

**Panel principal:**
- Chart de precio en tiempo real con TradingView Lightweight Charts
- Indicadores superpuestos: MA50 en verde, señales con marcadores
- Panel de posiciones abiertas con PnL en tiempo real (actualización cada segundo)
- Book de órdenes recientes

**Control de trading:**
- Selector de par para monitoreo individual
- Botón para cerrar posición manualmente (con confirmación)
- Ajuste de stop loss en tiempo real (drag sobre el chart o input)
- Vista multi-par: tabla de todos los pares con sus métricas

### 8.5 Página: Analytics (/analytics)

**Secciones:**

*Performance General*
- Equity curve completa desde inicio
- Comparación vs benchmark (BTC buy & hold)
- Tabla de métricas completa

*Análisis por Par*
- Ranking de pares por contribución al PnL
- Heatmap de correlación entre pares
- Performance individual de cada par (drill-down)

*Análisis de Trades*
- Distribución de retornos por trade (histograma)
- Scatter plot: duración vs retorno
- Calendario de actividad (como GitHub contributions)
- P&L por hora del día y día de la semana
- Racha máxima de wins/losses

*Costes de Ejecución*
- Total comisiones pagadas
- Slippage promedio realizado vs estimado
- Funding rates acumulado

### 8.6 Página: Configuración (/config)

Formularios estructurados para:

*Conexión Exchange*
- API Key y Secret (campo masked, guardado encriptado)
- Testnet / Mainnet toggle
- Test de conexión con feedback en tiempo real

*Estrategia*
- Todos los parámetros de la estrategia con valores por defecto
- Botón "Aplicar sin reiniciar" vs "Reiniciar bot"

*Gestión de Riesgo*
- Todos los parámetros del Risk Manager
- Simulador de position sizing: "Si entro a X precio, mi posición sería Y contratos / Z USDT"

*Notificaciones*
- Token de bot Telegram + Chat ID
- Configuración de qué eventos notificar (nueva señal, orden ejecutada, stop hit, circuit breaker)

*Sistema*
- Modo paper/live
- Timeframe de datos
- Intervalo de recálculo de señales

---

## 9. BASE DE DATOS — ESQUEMA COMPLETO

### 9.1 Tablas Principales

```sql
-- Pares monitoreados
CREATE TABLE pairs (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  symbol      VARCHAR(30) UNIQUE NOT NULL,  -- 'BTC/USDT:USDT'
  exchange    VARCHAR(20) NOT NULL,          -- 'binance', 'bybit'
  active      BOOLEAN DEFAULT true,
  added_at    TIMESTAMPTZ DEFAULT NOW()
);

-- Velas OHLCV (TimescaleDB hypertable)
CREATE TABLE candles (
  pair        VARCHAR(30) NOT NULL,
  timeframe   VARCHAR(5) NOT NULL,
  ts          TIMESTAMPTZ NOT NULL,
  open        NUMERIC(20,8),
  high        NUMERIC(20,8),
  low         NUMERIC(20,8),
  close       NUMERIC(20,8),
  volume      NUMERIC(20,8),
  PRIMARY KEY (pair, timeframe, ts)
);
SELECT create_hypertable('candles', 'ts');

-- Señales generadas
CREATE TABLE signals (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  pair        VARCHAR(30),
  timeframe   VARCHAR(5),
  signal_type VARCHAR(10),   -- 'long_entry', 'long_exit'
  price       NUMERIC(20,8),
  rsi_value   NUMERIC(10,4),
  ma_value    NUMERIC(20,8),
  confidence  NUMERIC(5,4),  -- 0.0 a 1.0
  acted_upon  BOOLEAN DEFAULT false,
  created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- Órdenes
CREATE TABLE orders (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  pair            VARCHAR(30),
  exchange_order_id VARCHAR(100),
  side            VARCHAR(4),
  type            VARCHAR(10),
  status          VARCHAR(20),
  amount          NUMERIC(20,8),
  price           NUMERIC(20,8),
  avg_fill_price  NUMERIC(20,8),
  filled_amount   NUMERIC(20,8),
  commission      NUMERIC(20,8),
  commission_asset VARCHAR(10),
  signal_id       UUID REFERENCES signals(id),
  is_paper        BOOLEAN DEFAULT false,
  created_at      TIMESTAMPTZ DEFAULT NOW(),
  updated_at      TIMESTAMPTZ,
  closed_at       TIMESTAMPTZ
);

-- Posiciones
CREATE TABLE positions (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  pair            VARCHAR(30),
  side            VARCHAR(5),  -- 'long'
  entry_price     NUMERIC(20,8),
  exit_price      NUMERIC(20,8),
  amount          NUMERIC(20,8),
  stop_loss       NUMERIC(20,8),
  take_profit     NUMERIC(20,8),
  pnl_realized    NUMERIC(20,8),
  pnl_unrealized  NUMERIC(20,8),
  commission_paid NUMERIC(20,8),
  funding_paid    NUMERIC(20,8),
  status          VARCHAR(10),  -- 'open', 'closed'
  open_order_id   UUID REFERENCES orders(id),
  close_order_id  UUID REFERENCES orders(id),
  is_paper        BOOLEAN DEFAULT false,
  opened_at       TIMESTAMPTZ DEFAULT NOW(),
  closed_at       TIMESTAMPTZ
);

-- Snapshots de portfolio (para equity curve)
CREATE TABLE portfolio_snapshots (
  ts              TIMESTAMPTZ PRIMARY KEY DEFAULT NOW(),
  equity          NUMERIC(20,8),
  cash            NUMERIC(20,8),
  open_positions_value NUMERIC(20,8),
  unrealized_pnl  NUMERIC(20,8),
  daily_pnl       NUMERIC(20,8),
  drawdown_pct    NUMERIC(10,4)
);
SELECT create_hypertable('portfolio_snapshots', 'ts');

-- Resultados de backtests
CREATE TABLE backtest_results (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name            VARCHAR(100),
  config          JSONB,          -- configuración completa del backtest
  metrics         JSONB,          -- todas las métricas calculadas
  equity_curve    JSONB,          -- array de puntos {ts, equity}
  trades          JSONB,          -- lista de trades
  wfa_windows     JSONB,          -- resultados WFA si aplica
  montecarlo      JSONB,          -- resultados Monte Carlo si aplica
  status          VARCHAR(20),    -- 'pending', 'running', 'completed', 'failed'
  progress        INTEGER,        -- 0-100
  created_at      TIMESTAMPTZ DEFAULT NOW(),
  completed_at    TIMESTAMPTZ
);

-- Configuración del sistema
CREATE TABLE system_config (
  key             VARCHAR(100) PRIMARY KEY,
  value           JSONB,
  updated_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Logs del sistema
CREATE TABLE system_logs (
  id              UUID DEFAULT gen_random_uuid(),
  ts              TIMESTAMPTZ DEFAULT NOW(),
  level           VARCHAR(10),   -- DEBUG, INFO, WARNING, ERROR, CRITICAL
  module          VARCHAR(50),
  message         TEXT,
  context         JSONB
);
SELECT create_hypertable('system_logs', 'ts');
```

---

## 10. SEGURIDAD

### 10.1 API Keys del Exchange

- Almacenadas encriptadas en base de datos (AES-256)
- Nunca expuestas en logs ni en la API del dashboard
- API keys de exchange deben crearse con **permisos mínimos**: solo trading, sin retiros
- Recomendación: IP whitelist en el exchange para la IP del servidor

### 10.2 Autenticación del Dashboard

- Autenticación por API key propia del sistema (header `X-API-Key`)
- Generada aleatoriamente en el primer setup
- Rate limiting en todos los endpoints (100 req/min por IP)
- CORS configurado para solo aceptar el dominio del frontend

### 10.3 Comunicación

- Toda comunicación entre frontend y backend via HTTPS (certificado auto-firmado para localhost, Let's Encrypt para VPS)
- WebSockets sobre WSS
- Variables de entorno para todos los secrets (nunca en código)

### 10.4 Consideraciones Operacionales

- **No dejar API keys en texto plano** en ningún archivo
- **Usar testnet** para todas las pruebas antes de ir live
- **Limitar la API key del exchange** a permisos de trading solamente (sin retiros)
- **Backup diario** de la base de datos (script automatizable con cron)

---

## 11. INFRAESTRUCTURA Y DESPLIEGUE

### 11.1 Docker Compose (Producción)

```yaml
# docker-compose.yml
version: '3.9'

services:
  postgres:
    image: timescale/timescaledb:latest-pg16
    environment:
      POSTGRES_DB: algobot
      POSTGRES_USER: algobot
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data

  backend:
    build: ./backend
    env_file: .env
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis
    volumes:
      - ./backend:/app
      - logs:/app/logs

  celery_worker:
    build: ./backend
    command: celery -A app.celery worker --loglevel=info
    env_file: .env
    depends_on:
      - postgres
      - redis

  celery_beat:
    build: ./backend
    command: celery -A app.celery beat --loglevel=info
    env_file: .env
    depends_on:
      - postgres
      - redis

  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - backend

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf

volumes:
  postgres_data:
  redis_data:
  logs:
```

### 11.2 Estructura de Directorios del Proyecto

```
algobot/
├── backend/
│   ├── app/
│   │   ├── main.py              # Entry point FastAPI
│   │   ├── config.py            # Settings (pydantic-settings)
│   │   ├── database.py          # Conexión SQLAlchemy
│   │   ├── models/              # Modelos SQLAlchemy
│   │   ├── schemas/             # Schemas Pydantic
│   │   ├── routers/             # Endpoints FastAPI
│   │   │   ├── data.py
│   │   │   ├── strategy.py
│   │   │   ├── backtest.py
│   │   │   ├── trading.py
│   │   │   ├── analytics.py
│   │   │   └── config.py
│   │   ├── services/            # Lógica de negocio
│   │   │   ├── data_fetcher.py
│   │   │   ├── strategy_engine.py
│   │   │   ├── risk_manager.py
│   │   │   ├── execution_engine.py
│   │   │   ├── backtest_engine.py
│   │   │   ├── paper_engine.py
│   │   │   └── analytics.py
│   │   ├── core/
│   │   │   ├── security.py
│   │   │   ├── websocket.py
│   │   │   └── notifications.py
│   │   └── tasks/               # Tareas Celery
│   │       ├── market_data.py
│   │       ├── signals.py
│   │       └── reporting.py
│   ├── tests/
│   ├── migrations/              # Alembic
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Overview.tsx
│   │   │   ├── Backtest.tsx
│   │   │   ├── LiveTrading.tsx
│   │   │   ├── Analytics.tsx
│   │   │   ├── Pairs.tsx
│   │   │   ├── Config.tsx
│   │   │   └── Logs.tsx
│   │   ├── components/
│   │   │   ├── charts/
│   │   │   ├── tables/
│   │   │   ├── forms/
│   │   │   └── ui/
│   │   ├── stores/              # Zustand stores
│   │   ├── hooks/               # Custom hooks
│   │   ├── api/                 # React Query + fetch
│   │   ├── types/               # TypeScript types
│   │   └── lib/                 # Utils
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   └── Dockerfile
│
├── docker-compose.yml
├── .env.example
└── README.md
```

### 11.3 Variables de Entorno (.env)

```bash
# Database
DATABASE_URL=postgresql+asyncpg://algobot:password@postgres:5432/algobot
REDIS_URL=redis://redis:6379/0

# Security
API_SECRET_KEY=<random_256bit_key>
ENCRYPTION_KEY=<random_256bit_key>

# Exchange (encriptado en DB, esto es solo para setup inicial)
BINANCE_API_KEY=
BINANCE_API_SECRET=
BYBIT_API_KEY=
BYBIT_API_SECRET=

# Telegram notifications
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=

# App config
ENVIRONMENT=production  # development | production
LOG_LEVEL=INFO
PAPER_MODE=true         # Empieza siempre en paper
```

---

## 12. NOTIFICACIONES (Telegram)

El sistema envía mensajes a Telegram para eventos críticos:

| Evento | Prioridad | Mensaje |
|--------|-----------|---------|
| Nueva señal detectada | INFO | 🔔 Señal LONG BTC/USDT @ $105,234 \| RSI: 24.3 |
| Orden ejecutada | INFO | ✅ Comprado 0.095 BTC @ $105,240 \| SL: $103,125 |
| Stop loss activado | WARNING | 🛑 Stop loss BTC/USDT \| PnL: -$52 (-0.52%) |
| Take profit / exit | SUCCESS | 🎯 Cerrado BTC/USDT \| PnL: +$134 (+1.34%) |
| Circuit breaker activo | CRITICAL | 🚨 CIRCUIT BREAKER: Daily loss limit alcanzado |
| Error de conexión | ERROR | ❌ Conexión perdida con Binance |
| Reconexión exitosa | INFO | 🔄 Reconectado a Binance |

---

## 13. REQUERIMIENTOS NO FUNCIONALES

| ID | Requerimiento | Valor objetivo |
|----|---------------|----------------|
| RNF-01 | Latencia API interna | < 50ms p95 |
| RNF-02 | Latencia envío orden al exchange | < 200ms desde señal |
| RNF-03 | Throughput WebSocket dashboard | 100 actualizaciones/seg |
| RNF-04 | Tiempo ejecución backtest 1 año / 1 par | < 5 segundos |
| RNF-05 | Tiempo ejecución WFA 12 ventanas / 10 pares | < 120 segundos |
| RNF-06 | Disponibilidad del sistema | > 99.5% |
| RNF-07 | Recuperación ante caída | < 30 segundos (reconexión automática) |
| RNF-08 | Capacidad pares simultáneos | 200+ sin degradación |
| RNF-09 | Retención de datos históricos | 3 años mínimo |
| RNF-10 | Backup de base de datos | Diario automático |

---

## 14. ROADMAP DE IMPLEMENTACIÓN

### Fase 1 — Core (Semanas 1-3)
- Setup del proyecto: Docker, PostgreSQL, Redis, FastAPI básico
- Módulo Data Fetcher: descarga histórica y WebSocket live
- Strategy Engine: cálculo MA50 + RSI2
- Paper Trading Engine: simulación básica sin exchange real
- Dashboard: esqueleto de páginas, conexión WS básica

### Fase 2 — Backtesting (Semanas 4-5)
- Motor de backtesting con vectorbt integrado
- WFA runner
- Monte Carlo simulation
- Dashboard: página de backtesting completa con gráficas

### Fase 3 — Risk & Execution (Semanas 6-7)
- Risk Manager completo con todos los circuit breakers
- Execution Engine con ccxt (Bybit primero)
- Position Tracker
- Pruebas en testnet de Bybit

### Fase 4 — Dashboard Completo (Semana 8)
- Analytics page con todas las métricas
- Charts avanzados (equity curve, drawdown, heatmap)
- Página de configuración completa
- Logs viewer

### Fase 5 — Live & Hardening (Semanas 9-10)
- Pruebas end-to-end en testnet
- Auditoría de seguridad
- Notificaciones Telegram
- Documentación de operación
- Primera ejecución live con capital mínimo

---

## 15. GLOSARIO

| Término | Definición |
|---------|------------|
| **WFA** | Walk-Forward Analysis: metodología de backtesting que divide el histórico en ventanas rolling de optimización + validación |
| **MA50** | Media móvil simple de 50 periodos, usada como filtro de tendencia |
| **RSI-2** | Relative Strength Index de 2 periodos, extremadamente sensible a movimientos de corto plazo |
| **Mean Reversion** | Estrategia que apuesta a que un precio desviado de su media volverá a ella |
| **Futuros Perpetuos** | Contratos de derivados sin fecha de vencimiento, comunes en crypto |
| **Funding Rate** | Pago periódico (cada 8h) entre longs y shorts en perpetuos para mantener el precio cercano al spot |
| **Paper Trading** | Simulación de trading sin dinero real |
| **Circuit Breaker** | Mecanismo automático que detiene el trading al alcanzar límites predefinidos de pérdida |
| **Position Sizing** | Cálculo del tamaño óptimo de cada posición en función del riesgo permitido |
| **Drawdown** | Caída porcentual desde el máximo histórico del portfolio |
| **Calmar Ratio** | CAGR dividido entre el drawdown máximo. Mide la eficiencia del retorno respecto al riesgo |
| **Profit Factor** | Ganancia bruta total dividida entre pérdida bruta total. >1.3 es aceptable, >2 es excelente |
| **OOS** | Out-of-Sample: periodo no usado para optimizar la estrategia |
| **ccxt** | Librería Python para conectar con 100+ exchanges via API unificada |
| **TimescaleDB** | Extensión de PostgreSQL optimizada para datos de series temporales |

---

*Documento generado para uso interno del proyecto AlgoBot.*  
*Versión 1.0 — Sujeto a revisiones durante el desarrollo.*
