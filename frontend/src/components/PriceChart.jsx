import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

export default function PriceChart({ data }) {
  return (
    <>
      <p className="legend">
        <span className="dot" style={{ background: '#1d4ed8' }} />Price
        <span className="dot" style={{ background: '#ea580c' }} />Smoothed average (SMMA)
      </p>
      <ResponsiveContainer width="100%" height={280}>
        <LineChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
          <CartesianGrid stroke="#e2e8f0" vertical={false} />
          <XAxis dataKey="date" stroke="#475569" tick={{ fontSize: 12 }} minTickGap={50} />
          <YAxis stroke="#475569" tick={{ fontSize: 12 }} domain={['auto', 'auto']} width={56} />
          <Tooltip contentStyle={{ background: '#ffffff', border: '2px solid #cbd5e1', borderRadius: 6 }} />
          <Line type="monotone" dataKey="close" name="Price" stroke="#1d4ed8" strokeWidth={2.5} dot={false} />
          <Line type="monotone" dataKey="smma" name="SMMA(14)" stroke="#ea580c" strokeWidth={2.5} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </>
  )
}
