import { useMemo, useRef, useState } from 'react'

function scoreToColor(score) {
  if (score > 0.7) return '#1fbe83'
  if (score > 0.4) return '#eab64f'
  return '#ef476f'
}

function VideoPlayer({
  videoUrl,
  scores = [],
  drops = [],
  highlightedRange,
  currentTime,
  onCurrentTimeChange,
}) {
  const videoRef = useRef(null)
  const [duration, setDuration] = useState(scores.at(-1)?.time || 60)
  const [hoverLeft, setHoverLeft] = useState(0)
  const [hoverTime, setHoverTime] = useState(null)

  const timelineDuration = useMemo(() => {
    const scoreDuration = scores.at(-1)?.time || 0
    return Math.max(duration, scoreDuration, 1)
  }, [duration, scores])

  const handleSeek = (event) => {
    const rect = event.currentTarget.getBoundingClientRect()
    const ratio = (event.clientX - rect.left) / rect.width
    const nextTime = Math.max(0, Math.min(timelineDuration, Math.floor(ratio * timelineDuration)))

    if (videoRef.current) videoRef.current.currentTime = nextTime
    onCurrentTimeChange(nextTime)
  }

  const handleHover = (event) => {
    const rect = event.currentTarget.getBoundingClientRect()
    const ratio = (event.clientX - rect.left) / rect.width
    const t = Math.max(0, Math.min(timelineDuration, Math.floor(ratio * timelineDuration)))
    setHoverLeft(ratio * 100)
    setHoverTime(t)
  }

  const jumpTo = (time) => {
    if (videoRef.current) videoRef.current.currentTime = time
    onCurrentTimeChange(time)
  }

  return (
    <section className="glass-panel p-4 md:p-5">
      <div className="overflow-hidden rounded-xl border border-slate-700/80 bg-black">
        <video
          ref={videoRef}
          src={videoUrl}
          controls
          className="aspect-video w-full"
          onLoadedMetadata={(e) => setDuration(Math.floor(e.currentTarget.duration || timelineDuration))}
          onTimeUpdate={(e) => onCurrentTimeChange(Math.floor(e.currentTarget.currentTime || 0))}
        />
      </div>

      <div className="mt-4">
        <div className="mb-2 flex items-center justify-between text-xs text-slate-400">
          <span>Timeline with Attention Overlay</span>
          <span>{currentTime}s / {timelineDuration}s</span>
        </div>

        <div
          className="relative h-14 cursor-pointer overflow-visible rounded-xl border border-slate-700/80 bg-slate-900/70"
          onClick={handleSeek}
          onMouseMove={handleHover}
          onMouseLeave={() => setHoverTime(null)}
        >
          {highlightedRange && (
            <div
              className="absolute inset-y-0 bg-cyan-400/10"
              style={{
                left: `${(highlightedRange[0] / timelineDuration) * 100}%`,
                width: `${((highlightedRange[1] - highlightedRange[0]) / timelineDuration) * 100}%`,
              }}
            />
          )}

          <div className="absolute inset-0 flex items-stretch overflow-hidden rounded-xl">
            {scores.map((point) => (
              <div
                key={point.time}
                className="h-full flex-1 opacity-70"
                style={{ backgroundColor: scoreToColor(point.score) }}
              />
            ))}
          </div>

          {drops.map((drop) => (
            <button
              key={`${drop.start}-${drop.end}`}
              title={`Drop: ${drop.start}s-${drop.end}s`}
              className="absolute top-1/2 h-5 w-1 -translate-y-1/2 rounded-full bg-rose-400 shadow-[0_0_10px_rgba(244,63,94,0.8)]"
              style={{ left: `${(drop.start / timelineDuration) * 100}%` }}
              onClick={(e) => {
                e.stopPropagation()
                jumpTo(drop.start)
              }}
            />
          ))}

          <div
            className="absolute bottom-0 top-0 w-[2px] bg-cyan-300"
            style={{ left: `${(currentTime / timelineDuration) * 100}%` }}
          />

          {hoverTime !== null && (
            <div
              className="absolute -top-28 w-28 -translate-x-1/2 rounded-lg border border-slate-600 bg-slate-900 p-2 shadow-xl"
              style={{ left: `${hoverLeft}%` }}
            >
              <div className="mb-1 h-12 rounded bg-[radial-gradient(circle_at_30%_20%,#1c3a5b,#09111e)]" />
              <p className="text-center text-[11px] text-slate-200">Frame {hoverTime}s</p>
            </div>
          )}
        </div>
      </div>
    </section>
  )
}

export default VideoPlayer
