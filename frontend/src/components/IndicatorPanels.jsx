import { LineChart, Line, BarChart, Bar, Cell, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine } from 'recharts'

const tooltipStyle = { background: '#ffffff', border: '2px solid #cbd5e1', borderRadius: 6 }

export function RsiChart({ data }) {
  return (
    <ResponsiveContainer width="100%" height={200}>
      <LineChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
        <CartesianGrid stroke="#e2e8f0" vertical={false} />
        <XAxis dataKey="date" stroke="#475569" tick={{ fontSize: 12 }} minTickGap={50} />
        <YAxis stroke="#475569" tick={{ fontSize: 12 }} domain={[0, 100]} width={36} />
        <ReferenceLine y={70} stroke="#b91c1c" strokeDasharray="4 4" />
        <ReferenceLine y={30} stroke="#15803d" strokeDasharray="4 4" />
        <Tooltip contentStyle={tooltipStyle} />
        <Line type="monotone" dataKey="rsi" name="RSI" stroke="#7c3aed" strokeWidth={2.5} dot={false} />
      </LineChart>
    </ResponsiveContainer>
  )
}

export function MacdChart({ data }) {
  return (
    <ResponsiveContainer width="100%" height={200}>
      <BarChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
        <CartesianGrid stroke="#e2e8f0" vertical={false} />
        <XAxis dataKey="date" stroke="#475569" tick={{ fontSize: 12 }} minTickGap={50} />
        <YAxis stroke="#475569" tick={{ fontSize: 12 }} width={44} />
        <ReferenceLine y={0} stroke="#475569" />
        <Tooltip contentStyle={tooltipStyle} />
        <Bar dataKey="macd_hist" name="MACD histogram">
          {data.map((d, i) => (
            <Cell key={i} fill={d.macd_hist >= 0 ? '#15803d' : '#b91c1c'} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  )
}
