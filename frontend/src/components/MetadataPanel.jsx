function scoreClass(value) {
  if (value >= 0.7) return 'text-rose-300'
  if (value >= 0.4) return 'text-amber-300'
  return 'text-emerald-300'
}

function riskCellBackground(value) {
  const opacity = Math.max(0.12, Math.min(0.55, value))
  return `rgba(244, 63, 94, ${opacity})`
}

function MetadataPanel({ metadata = [], summary, onJumpTo }) {
  const riskyFrames = [...metadata]
    .sort((a, b) => b.attention_drop_risk - a.attention_drop_risk)
    .slice(0, 10)
  const avgRisk =
    metadata.length > 0
      ? metadata.reduce((sum, row) => sum + row.attention_drop_risk, 0) / metadata.length
      : 0

  return (
    <section className="glass-panel p-4">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="panel-title">Frame Metadata Intelligence</h3>
        <p className="text-xs text-slate-400">
          {summary ? `${summary.processed_frames} processed @ ${summary.processed_fps} fps` : 'No metadata yet'}
        </p>
      </div>

      <div className="mb-3 grid grid-cols-2 gap-2 text-xs text-slate-300 md:grid-cols-4">
        <div className="rounded-lg border border-slate-700/80 bg-slate-900/70 px-2 py-1.5">
          Rows: <span className="font-semibold text-slate-100">{metadata.length}</span>
        </div>
        <div className="rounded-lg border border-slate-700/80 bg-slate-900/70 px-2 py-1.5">
          Avg Risk: <span className="font-semibold text-slate-100">{(avgRisk * 100).toFixed(1)}%</span>
        </div>
        <div className="rounded-lg border border-slate-700/80 bg-slate-900/70 px-2 py-1.5">
          Resolution:{' '}
          <span className="font-semibold text-slate-100">
            {summary?.frame_width || '-'} x {summary?.frame_height || '-'}
          </span>
        </div>
        <div className="rounded-lg border border-slate-700/80 bg-slate-900/70 px-2 py-1.5">
          Duration:{' '}
          <span className="font-semibold text-slate-100">{summary?.duration_seconds ?? '-'}s</span>
        </div>
      </div>

      {!!riskyFrames.length && (
        <div className="mb-3 rounded-xl border border-slate-700/80 bg-slate-900/70 p-3">
          <p className="text-xs uppercase tracking-wide text-slate-400">Top Attention Risk Frames</p>
          <div className="mt-2 flex flex-wrap gap-2">
            {riskyFrames.map((item) => (
              <button
                key={`${item.frame_id}-${item.timestamp}`}
                className="feedback-btn px-2 py-1 text-xs"
                onClick={() => onJumpTo(item.timestamp)}
                title={`t=${item.timestamp}s, risk=${Math.round(item.attention_drop_risk * 100)}%`}
              >
                {item.timestamp}s | {Math.round(item.attention_drop_risk * 100)}%
              </button>
            ))}
          </div>
        </div>
      )}

      <div className="metadata-table-wrap max-h-[24rem] overflow-auto rounded-xl border border-slate-700/80">
        <table className="w-[1120px] border-collapse text-left text-xs font-mono">
          <thead className="sticky top-0 bg-slate-900/95 text-slate-300">
            <tr>
              <th className="sticky left-0 z-20 w-[92px] bg-slate-900/95 px-2 py-2">time (s)</th>
              <th className="sticky left-[92px] z-20 w-[88px] bg-slate-900/95 px-2 py-2">frame</th>
              <th className="w-[90px] px-2 py-2">scene</th>
              <th className="w-[96px] px-2 py-2">motion</th>
              <th className="w-[116px] px-2 py-2">brightness</th>
              <th className="w-[96px] px-2 py-2">edge</th>
              <th className="w-[92px] px-2 py-2">humans</th>
              <th className="w-[96px] px-2 py-2">pacing</th>
              <th className="w-[122px] px-2 py-2">variation</th>
              <th className="w-[120px] px-2 py-2">drop risk</th>
            </tr>
          </thead>
          <tbody>
            {metadata.map((item) => (
              <tr
                key={`${item.frame_id}-${item.timestamp}`}
                className="border-t border-slate-800/90 text-slate-200 hover:bg-slate-800/50"
              >
                <td className="sticky left-0 z-10 bg-slate-950/95 px-2 py-2">
                  <button className="font-semibold text-cyan-300 hover:text-cyan-200" onClick={() => onJumpTo(item.timestamp)}>
                    {item.timestamp.toFixed(1)}
                  </button>
                </td>
                <td className="sticky left-[92px] z-10 bg-slate-950/95 px-2 py-2">{item.frame_id}</td>
                <td className="px-2 py-2">{item.scene_change ? 'change' : 'stable'}</td>
                <td className="px-2 py-2">{item.motion_score.toFixed(4)}</td>
                <td className="px-2 py-2">{item.brightness_score.toFixed(4)}</td>
                <td className="px-2 py-2">{item.edge_density.toFixed(4)}</td>
                <td className="px-2 py-2">{item.human_count}</td>
                <td className="px-2 py-2">{item.pacing_score.toFixed(4)}</td>
                <td className="px-2 py-2">{item.visual_variation_score.toFixed(4)}</td>
                <td className="px-2 py-2">
                  <span
                    className={`inline-flex min-w-[5rem] justify-center rounded-md px-2 py-1 font-semibold ${scoreClass(item.attention_drop_risk)}`}
                    style={{ backgroundColor: riskCellBackground(item.attention_drop_risk) }}
                  >
                    {(item.attention_drop_risk * 100).toFixed(1)}%
                  </span>
                </td>
              </tr>
            ))}

            {!metadata.length && (
              <tr>
                <td colSpan={10} className="px-3 py-6 text-center text-slate-400">
                  Upload a video to generate frame-level metadata.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </section>
  )
}

export default MetadataPanel
