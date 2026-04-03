import { FiAlertCircle, FiClock } from 'react-icons/fi'

function InsightsPanel({ insights = [], onSelectInsight }) {
  return (
    <section className="glass-panel p-4">
      <h3 className="panel-title mb-3">Insights</h3>

      <div className="space-y-2">
        {insights.map((insight) => (
          <button
            key={`${insight.type}-${insight.time_range[0]}`}
            onClick={() => onSelectInsight(insight.time_range)}
            className="w-full rounded-xl border border-slate-700/80 bg-slate-900/70 p-3 text-left transition hover:border-cyan-500/70"
          >
            <div className="mb-2 flex items-center gap-2 text-sm font-medium text-slate-100">
              <FiAlertCircle className="text-amber-300" />
              {insight.type.replaceAll('_', ' ')}
            </div>
            <p className="text-xs text-slate-300">{insight.description}</p>
            <p className="mt-2 inline-flex items-center gap-1 text-xs text-slate-400">
              <FiClock /> {insight.time_range[0]}s - {insight.time_range[1]}s
            </p>
          </button>
        ))}

        {!insights.length && <p className="text-sm text-slate-400">No insights available yet.</p>}
      </div>
    </section>
  )
}

export default InsightsPanel
