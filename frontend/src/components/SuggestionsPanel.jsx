import { FiThumbsDown, FiThumbsUp } from 'react-icons/fi'

function SuggestionsPanel({ drops = [], onJumpTo, onFeedback, pendingFeedback }) {
  return (
    <section className="glass-panel p-4">
      <h3 className="panel-title mb-3">Suggestions</h3>

      <div className="space-y-3">
        {drops.map((drop) => (
          <article
            key={`${drop.start}-${drop.end}`}
            className="rounded-xl border border-slate-700/80 bg-slate-900/70 p-3"
          >
            <button
              onClick={() => onJumpTo(drop.start, drop.end)}
              className="text-left text-sm font-medium text-cyan-300 hover:text-cyan-200"
            >
              {drop.suggestion}
            </button>
            <p className="mt-2 text-xs text-slate-400">Reason: {drop.reason}</p>
            <p className="mt-1 text-xs text-slate-400">
              Confidence: {Math.round(drop.confidence * 100)}%
            </p>

            <div className="mt-3 flex items-center gap-2">
              <button
                onClick={() => onFeedback(drop.start, 'accurate')}
                disabled={pendingFeedback}
                className="feedback-btn"
              >
                <FiThumbsUp />
              </button>
              <button
                onClick={() => onFeedback(drop.start, 'not_accurate')}
                disabled={pendingFeedback}
                className="feedback-btn"
              >
                <FiThumbsDown />
              </button>
            </div>
          </article>
        ))}

        {!drops.length && (
          <p className="text-sm text-slate-400">No major drops detected. Suggestions will appear after upload.</p>
        )}
      </div>
    </section>
  )
}

export default SuggestionsPanel
