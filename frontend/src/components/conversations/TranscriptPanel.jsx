import { useEffect, useRef } from 'react'
import { MessageBubble } from './MessageBubble'

<<<<<<< HEAD
export function TranscriptPanel({ messages = [], emptyMessage }) {
=======
export function TranscriptPanel({ messages = [] }) {
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
  const scrollRef = useRef(null)

  useEffect(() => {
    const el = scrollRef.current
    if (el) el.scrollTop = el.scrollHeight
  }, [messages])

  return (
    <div className="flex flex-col">
<<<<<<< HEAD
      <div className="flex items-center justify-between border-b border-slate-200 pb-3">
        <div>
          <h3 className="text-base font-semibold text-secondary">Reception Conversation</h3>
          <p className="text-xs text-slate-500">
            Shared voice and text transcript for your current Care Plus session.
          </p>
        </div>
      </div>
=======
      <h3 className="text-lg font-medium tracking-[-0.02em] text-cream">Transcript</h3>
      <p className="mt-1 text-sm text-sand">Your conversation appears here as it happens.</p>
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd

      <div
        ref={scrollRef}
        role="log"
        aria-label="Conversation transcript"
        tabIndex={0}
<<<<<<< HEAD
        className="care-scrollbar mt-4 flex h-[340px] flex-col gap-4 overflow-y-auto rounded-lg pr-2 outline-none focus-visible:ring-2 focus-visible:ring-primary"
      >
        {messages.length === 0 ? (
          <div className="my-auto rounded-xl border border-dashed border-slate-200 bg-slate-50 p-6 text-center text-sm text-slate-600">
            {emptyMessage ||
              'Start speaking with the voice receptionist or send a message below to check doctor availability, book, reschedule, or ask clinic questions.'}
          </div>
        ) : (
          messages.map((msg, index) => (
            <MessageBubble key={msg.id || `${index}-${msg.role || msg.speaker}`} message={msg} />
          ))
=======
        className="vox-scrollbar mt-6 flex max-h-[420px] min-h-[200px] flex-col gap-7 overflow-y-auto rounded-sm pr-2 outline-none focus-visible:ring-2 focus-visible:ring-ember/60"
      >
        {messages.length === 0 ? (
          <p className="my-auto py-10 text-sm text-dust">
            No messages yet. Start a conversation and the transcript will appear here.
          </p>
        ) : (
          messages.map((msg) => <MessageBubble key={msg.id} message={msg} />)
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
        )}
      </div>
    </div>
  )
}
