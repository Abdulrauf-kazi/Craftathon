import { useState } from 'react'
import { FiMessageCircle, FiSend } from 'react-icons/fi'

function ChatPanel({ onAsk, pending, defaultPrompt }) {
  const [question, setQuestion] = useState(defaultPrompt || 'Why did attention drop?')
  const [answer, setAnswer] = useState(null)

  const handleSubmit = async (event) => {
    event.preventDefault()
    if (!question.trim()) return

    const response = await onAsk(question.trim())
    if (response) setAnswer(response)
  }

  return (
    <section className="glass-panel p-4">
      <div className="mb-3 flex items-center gap-2">
        <FiMessageCircle className="text-cyan-300" />
        <h3 className="panel-title">Analysis Chat</h3>
      </div>

      <form onSubmit={handleSubmit} className="space-y-3">
        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          rows={3}
          placeholder="Ask about drops, summary, or any timestamp..."
          className="w-full resize-none rounded-xl border border-slate-700/80 bg-slate-900/70 p-3 text-sm text-slate-100 outline-none transition focus:border-cyan-400"
        />

        <button type="submit" disabled={pending} className="feedback-btn w-full gap-2 px-3 py-2 text-sm">
          <FiSend />
          {pending ? 'Thinking...' : 'Ask AI'}
        </button>
      </form>

      {answer && (
        <article className="mt-4 rounded-xl border border-slate-700/80 bg-slate-900/70 p-3">
          <p className="text-sm text-slate-100">{answer.answer}</p>
          <p className="mt-2 text-xs text-slate-400">Confidence: {Math.round(answer.confidence * 100)}%</p>
          {!!answer.evidence?.length && (
            <ul className="mt-2 space-y-1 text-xs text-slate-400">
              {answer.evidence.map((item, idx) => (
                <li key={`${item}-${idx}`}>- {item}</li>
              ))}
            </ul>
          )}
        </article>
      )}
    </section>
  )
}

export default ChatPanel
