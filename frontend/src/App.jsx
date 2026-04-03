import { useEffect, useMemo, useState } from 'react'
import toast, { Toaster } from 'react-hot-toast'
import AttentionChart from './components/AttentionChart'
import Heatmap from './components/Heatmap'
import InsightsPanel from './components/InsightsPanel'
import SuggestionsPanel from './components/SuggestionsPanel'
import SummaryBar from './components/SummaryBar'
import UploadSection from './components/UploadSection'
import VideoPlayer from './components/VideoPlayer'
import { fetchAnalysis, submitSuggestionFeedback, uploadVideo } from './services/analysisApi'
import { getSmartTags } from './utils/analysisUtils'

function App() {
  const [analysis, setAnalysis] = useState(null)
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [feedbackLoading, setFeedbackLoading] = useState(false)
  const [error, setError] = useState('')
  const [currentTime, setCurrentTime] = useState(0)
  const [highlightedRange, setHighlightedRange] = useState(null)

  const loadAnalysis = async () => {
    try {
      setLoading(true)
      setError('')
      const data = await fetchAnalysis()
      setAnalysis(data)
    } catch (err) {
      setError('Unable to fetch analysis. Please verify the backend server is running.')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadAnalysis()
  }, [])

  const avgScore = useMemo(() => {
    if (!analysis?.attention_scores?.length) return 0
    const total = analysis.attention_scores.reduce((sum, item) => sum + item.score, 0)
    return total / analysis.attention_scores.length
  }, [analysis])

  const smartTags = useMemo(() => getSmartTags(analysis), [analysis])

  const handleUpload = async (file) => {
    try {
      setUploading(true)
      const response = await uploadVideo(file)
      toast.success(`Upload accepted: ${response.filename}`)
      await loadAnalysis()
    } catch (err) {
      console.error(err)
      toast.error('Upload failed. Try another file.')
    } finally {
      setUploading(false)
    }
  }

  const handleSuggestionFeedback = async (timestamp, feedback) => {
    try {
      setFeedbackLoading(true)
      await submitSuggestionFeedback(timestamp, feedback)
      toast.success('Feedback submitted. Thank you!')
    } catch (err) {
      console.error(err)
      toast.error('Unable to submit feedback.')
    } finally {
      setFeedbackLoading(false)
    }
  }

  const handleJumpToSegment = (start, end) => {
    setCurrentTime(start)
    setHighlightedRange([start, end])
  }

  if (loading) {
    return (
      <main className="app-shell">
        <div className="mx-auto max-w-6xl">
          <div className="glass-panel flex h-56 items-center justify-center">
            <p className="animate-pulse text-slate-300">Loading attention intelligence...</p>
          </div>
        </div>
      </main>
    )
  }

  if (error) {
    return (
      <main className="app-shell">
        <div className="mx-auto max-w-6xl">
          <div className="glass-panel flex h-56 flex-col items-center justify-center gap-4 p-6 text-center">
            <p className="text-rose-300">{error}</p>
            <button onClick={loadAnalysis} className="feedback-btn px-4 py-2 text-sm">
              Retry
            </button>
          </div>
        </div>
      </main>
    )
  }

  return (
    <main className="app-shell">
      <Toaster position="top-right" toastOptions={{ style: { background: '#172334', color: '#e2e8f0' } }} />

      <div className="mx-auto flex w-full max-w-7xl flex-col gap-4 lg:gap-5">
        <SummaryBar summary={analysis.summary} avgScore={avgScore} tags={smartTags} />
        <UploadSection onUpload={handleUpload} isUploading={uploading} />

        <section className="grid gap-4 lg:grid-cols-12 lg:gap-5">
          <div className="space-y-4 lg:col-span-5">
            <VideoPlayer
              videoUrl={analysis.video_url}
              scores={analysis.attention_scores}
              drops={analysis.drops}
              highlightedRange={highlightedRange}
              currentTime={currentTime}
              onCurrentTimeChange={setCurrentTime}
            />
            <Heatmap points={analysis.attention_scores} highlightedRange={highlightedRange} />
          </div>

          <div className="lg:col-span-4">
            <AttentionChart
              points={analysis.attention_scores}
              drops={analysis.drops}
              onJumpToTime={(t) => setCurrentTime(t)}
            />
          </div>

          <div className="space-y-4 lg:col-span-3">
            <InsightsPanel insights={analysis.insights} onSelectInsight={setHighlightedRange} />
            <SuggestionsPanel
              drops={analysis.drops}
              pendingFeedback={feedbackLoading}
              onJumpTo={handleJumpToSegment}
              onFeedback={handleSuggestionFeedback}
            />
          </div>
        </section>
      </div>
    </main>
  )
}

export default App
