import {
  CartesianGrid,
  Line,
  LineChart,
  ReferenceArea,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

function AttentionChart({ points = [], drops = [], onJumpToTime }) {
  return (
    <section className="glass-panel h-[360px] p-4 md:p-5">
      <div className="mb-4 flex items-center justify-between">
        <h3 className="panel-title">Attention Over Time</h3>
        <p className="text-xs text-slate-400">Green &gt; 0.7, Yellow 0.4-0.7, Red &lt; 0.4</p>
      </div>

      <ResponsiveContainer width="100%" height="88%">
        <LineChart data={points} margin={{ top: 10, right: 12, left: 0, bottom: 6 }}>
          <CartesianGrid strokeDasharray="4 4" stroke="#263445" />
          <XAxis dataKey="time" tick={{ fill: '#9fb2c8', fontSize: 12 }} tickLine={false} />
          <YAxis
            domain={[0, 1]}
            tick={{ fill: '#9fb2c8', fontSize: 12 }}
            tickLine={false}
            width={30}
          />
          <Tooltip
            contentStyle={{
              borderRadius: 12,
              border: '1px solid #334155',
              backgroundColor: '#111a26',
              color: '#f8fafc',
            }}
            formatter={(value) => `${Math.round(value * 100)}%`}
          />

          <ReferenceArea y1={0.7} y2={1} fill="#15803d" fillOpacity={0.1} />
          <ReferenceArea y1={0.4} y2={0.7} fill="#ca8a04" fillOpacity={0.1} />
          <ReferenceArea y1={0} y2={0.4} fill="#be123c" fillOpacity={0.12} />

          {drops.map((drop) => (
            <ReferenceArea
              key={`${drop.start}-${drop.end}`}
              x1={drop.start}
              x2={drop.end}
              fill="#ef4444"
              fillOpacity={0.12}
              onClick={() => onJumpToTime(drop.start)}
            />
          ))}

          <Line
            type="monotone"
            dataKey="score"
            stroke="#22d3ee"
            strokeWidth={3}
            dot={false}
            activeDot={{ r: 5, fill: '#67e8f9' }}
            animationDuration={800}
          />
        </LineChart>
      </ResponsiveContainer>
    </section>
  )
}

export default AttentionChart
