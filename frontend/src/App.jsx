import { useState } from 'react'
import { api } from './api'
import PriceChart from './components/PriceChart'
import { RsiChart, MacdChart } from './components/IndicatorPanels'

const EXAMPLES = ['AAPL', 'TSLA', 'MSFT', 'INFY.NS', 'RELIANCE.NS']

export default function App() {
  const [ticker, setTicker] = useState('AAPL')
  const [step, setStep] = useState('')
  const [error, setError] = useState(null)
  const [history, setHistory] = useState([])
  const [prediction, setPrediction] = useState(null)
  const [email, setEmail] = useState('')
  const [threshold, setThreshold] = useState('2')
  const [alertStatus, setAlertStatus] = useState(null)

  const busy = step !== ''
  const latest = history.length ? history[history.length - 1] : null
  const rsi = latest?.rsi
  const change = latest && prediction
    ? ((prediction.predicted_close - latest.close) / latest.close) * 100
    : null

  function rsiMeaning(v) {
    if (v == null) return '-'
    if (v > 70) return 'Overbought (may fall)'
    if (v < 30) return 'Oversold (may rise)'
    return 'Normal'
  }

  // One button does everything: fetch data, train the model, predict.
  async function analyze(e) {
    e?.preventDefault()
    const t = ticker.trim().toUpperCase()
    if (!t) return
    setError(null)
    setPrediction(null)
    setAlertStatus(null)
    try {
      setStep('Step 1 of 3: downloading price data...')
      await api.analyze(t, '1y')
      setHistory(await api.history(t, 250))
      setStep('Step 2 of 3: training the prediction model (10-30 seconds)...')
      await api.train(t)
      setStep('Step 3 of 3: making the prediction...')
      setPrediction(await api.predict(t))
    } catch (err) {
      setError(err.message)
    } finally {
      setStep('')
    }
  }

  async function saveAlert(e) {
    e.preventDefault()
    try {
      await api.createAlert(ticker, email, parseFloat(threshold))
      setAlertStatus({ good: true, text: `Alert saved. We will email you if ${ticker} is predicted to move more than ${threshold}%.` })
    } catch (err) {
      setAlertStatus({ good: false, text: `Could not save alert: ${err.message}` })
    }
  }

  return (
    <>
      <div className="header">
        <div className="header-inner">
          <h1>Stock Trend Analyzer</h1>
          <p>Type a stock symbol. Get a chart and a prediction for the next day.</p>
        </div>
      </div>

      <div className="app">
        <form className="card" onSubmit={analyze}>
          <h2>Enter a stock symbol</h2>
          <p className="hint">US stocks like AAPL. Indian NSE stocks end with .NS (for example INFY.NS).</p>
          <div className="row">
            <input
              className="ticker-input"
              value={ticker}
              onChange={(e) => setTicker(e.target.value.toUpperCase())}
              maxLength={12}
              placeholder="AAPL"
            />
            <button className="btn" type="submit" disabled={busy || !ticker}>
              {busy ? 'Working...' : 'Analyze'}
            </button>
          </div>
          <div className="examples">
            Try:
            {EXAMPLES.map((x) => (
              <button type="button" key={x} className="chip" onClick={() => setTicker(x)}>{x}</button>
            ))}
          </div>
        </form>

        {busy && <div className="message info">{step}</div>}
        {error && <div className="message error">{error}</div>}

        {prediction && latest && (
          <div className="card">
            <div className="verdict">
              <div className={`verdict-box ${prediction.trend === 'UP' ? 'up' : 'down'}`}>
                {prediction.trend === 'UP' ? '▲ Likely UP' : '▼ Likely DOWN'}
              </div>
              <div className="verdict-text">
                <p><b>{ticker}</b> may close at <b>{prediction.predicted_close.toFixed(2)}</b> on {prediction.target_date}.</p>
                <p>That is {change >= 0 ? '+' : ''}{change.toFixed(2)}% from today's {latest.close.toFixed(2)}.</p>
              </div>
            </div>
          </div>
        )}

        {latest && (
          <div className="stats">
            <div className="stat"><div className="label">Latest price</div><div className="value">{latest.close.toFixed(2)}</div></div>
            <div className="stat"><div className="label">RSI (strength)</div><div className="value">{rsi != null ? rsi.toFixed(0) : '-'}</div><div className="label">{rsiMeaning(rsi)}</div></div>
            <div className="stat"><div className="label">Momentum (MACD)</div><div className="value" style={{ color: latest.macd_hist >= 0 ? '#15803d' : '#b91c1c' }}>{latest.macd_hist >= 0 ? 'Rising' : 'Falling'}</div></div>
          </div>
        )}

        {history.length > 0 && (
          <>
            <div className="card">
              <h2>Price chart</h2>
              <p className="hint">The orange line is a smoothed average. When the price is above it, the trend is usually up.</p>
              <PriceChart data={history} />
            </div>

            <div className="card">
              <h2>RSI</h2>
              <p className="hint">Above 70 (red line) = overbought. Below 30 (green line) = oversold.</p>
              <RsiChart data={history} />
            </div>

            <div className="card">
              <h2>MACD momentum</h2>
              <p className="hint">Green bars = buyers are stronger. Red bars = sellers are stronger.</p>
              <MacdChart data={history} />
            </div>

            <form className="card" onSubmit={saveAlert}>
              <h2>Email alert (optional)</h2>
              <p className="hint">Get an email when the predicted move for {ticker} is bigger than your percentage.</p>
              <div className="row">
                <input type="email" required placeholder="you@example.com" value={email} onChange={(e) => setEmail(e.target.value)} />
                <input type="number" step="0.1" min="0.1" style={{ width: 90 }} value={threshold} onChange={(e) => setThreshold(e.target.value)} />
                <span>%</span>
                <button className="btn btn-orange" type="submit">Save alert</button>
              </div>
              {alertStatus && <div className={`status-line ${alertStatus.good ? 'good' : 'dim'}`}>{alertStatus.text}</div>}
            </form>
          </>
        )}

        <p className="footer-note">Predictions come from a simple LSTM model. This is a class project, not financial advice.</p>
      </div>
    </>
  )
}
