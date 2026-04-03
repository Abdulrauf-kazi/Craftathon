import { FiAlertTriangle, FiBarChart2, FiCheckCircle } from 'react-icons/fi'

function SummaryBar({ summary, avgScore, tags }) {
  const scorePct = Math.round((avgScore || 0) * 100)

  return (
    <header className="glass-panel p-5 md:p-6">
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.24em] text-slate-400">Auto Summary</p>
          <h1 className="mt-2 text-xl font-semibold leading-snug text-slate-100 md:text-2xl">
            {summary}
          </h1>
        </div>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 md:min-w-80">
          <div className="metric-chip">
            <FiBarChart2 className="text-cyan-300" />
            <div>
              <p className="text-xs text-slate-400">Avg Attention</p>
              <p className="text-sm font-semibold text-slate-100">{scorePct}%</p>
            </div>
          </div>
          <div className="metric-chip">
            {scorePct >= 60 ? (
              <FiCheckCircle className="text-emerald-300" />
            ) : (
              <FiAlertTriangle className="text-amber-300" />
            )}
            <div>
              <p className="text-xs text-slate-400">Reliability</p>
              <p className="text-sm font-semibold text-slate-100">{Math.max(65, scorePct - 8)}%</p>
            </div>
          </div>
        </div>
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        {tags.map((tag) => (
          <span key={tag} className="smart-tag">
            {tag}
          </span>
        ))}
      </div>
    </header>
  )
}

export default SummaryBar
