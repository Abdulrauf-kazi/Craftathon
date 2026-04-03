function getColor(score) {
  if (score > 0.7) return '#20c997'
  if (score > 0.4) return '#f6c85f'
  return '#f45b69'
}

function Heatmap({ points = [], highlightedRange }) {
  return (
    <section className="glass-panel p-4">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="panel-title">Attention Heatmap</h3>
        <p className="text-xs text-slate-400">Quick scan of intensity across the timeline</p>
      </div>

      <div className="relative flex h-12 overflow-hidden rounded-xl border border-slate-700/80">
        {points.map((p) => {
          const active =
            highlightedRange && p.time >= highlightedRange[0] && p.time <= highlightedRange[1]
          return (
            <div
              key={p.time}
              title={`${p.time}s - ${Math.round(p.score * 100)}%`}
              className={`h-full flex-1 transition ${active ? 'opacity-100' : 'opacity-85'}`}
              style={{ background: getColor(p.score) }}
            />
          )
        })}
      </div>

      <div className="mt-3 flex items-center gap-4 text-xs text-slate-400">
        <span className="inline-flex items-center gap-1">
          <i className="h-2.5 w-2.5 rounded-full bg-emerald-400" /> High
        </span>
        <span className="inline-flex items-center gap-1">
          <i className="h-2.5 w-2.5 rounded-full bg-amber-300" /> Medium
        </span>
        <span className="inline-flex items-center gap-1">
          <i className="h-2.5 w-2.5 rounded-full bg-rose-400" /> Low
        </span>
      </div>
    </section>
  )
}

export default Heatmap
