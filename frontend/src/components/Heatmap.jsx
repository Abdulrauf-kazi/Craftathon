function getRelativeColor(value) {
  const hue = 5 + value * 130
  return `hsl(${hue}, 82%, 58%)`
}

function Heatmap({ points = [], highlightedRange }) {
  const scores = points.map((p) => p.score)
  const minScore = scores.length ? Math.min(...scores) : 0
  const maxScore = scores.length ? Math.max(...scores) : 1
  const avgScore = scores.length ? scores.reduce((sum, score) => sum + score, 0) / scores.length : 0
  const span = Math.max(0.0001, maxScore - minScore)

  return (
    <section className="glass-panel p-4">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="panel-title">Attention Heatmap</h3>
        <p className="text-xs text-slate-400">Relative intensity across this video</p>
      </div>

      <div className="relative flex h-12 overflow-hidden rounded-xl border border-slate-700/80">
        {points.map((p) => {
          const relativeScore = (p.score - minScore) / span
          const active =
            highlightedRange && p.time >= highlightedRange[0] && p.time <= highlightedRange[1]
          return (
            <div
              key={p.time}
              title={`${p.time}s | abs ${Math.round(p.score * 100)}% | rel ${Math.round(relativeScore * 100)}%`}
              className={`h-full flex-1 transition ${active ? 'opacity-100' : 'opacity-85'}`}
              style={{ background: getRelativeColor(relativeScore) }}
            />
          )
        })}
      </div>

      <div className="mt-3 grid grid-cols-2 gap-2 text-xs text-slate-400 md:grid-cols-4">
        <span className="rounded-md border border-slate-700/80 bg-slate-900/70 px-2 py-1">
          Min: {minScore.toFixed(2)}
        </span>
        <span className="rounded-md border border-slate-700/80 bg-slate-900/70 px-2 py-1">
          Avg: {avgScore.toFixed(2)}
        </span>
        <span className="rounded-md border border-slate-700/80 bg-slate-900/70 px-2 py-1">
          Max: {maxScore.toFixed(2)}
        </span>
        <span className="rounded-md border border-slate-700/80 bg-slate-900/70 px-2 py-1">
          Range: {span.toFixed(2)}
        </span>
      </div>

      <div className="mt-3 flex items-center gap-4 text-xs text-slate-400">
        <span className="inline-flex items-center gap-1">
          <i className="h-2.5 w-2.5 rounded-full bg-rose-400" /> Low relative
        </span>
        <span className="inline-flex items-center gap-1">
          <i className="h-2.5 w-2.5 rounded-full bg-amber-300" /> Mid relative
        </span>
        <span className="inline-flex items-center gap-1">
          <i className="h-2.5 w-2.5 rounded-full bg-emerald-400" /> High relative
        </span>
      </div>
    </section>
  )
}

export default Heatmap
