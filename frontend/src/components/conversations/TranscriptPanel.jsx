import { useEffect, useRef } from 'react'
import { MessageBubble } from './MessageBubble'

export function TranscriptPanel({ messages = [], emptyMessage }) {
  const scrollRef = useRef(null)

  useEffect(() => {
    const el = scrollRef.current
    if (el) el.scrollTop = el.scrollHeight
  }, [messages])

  return (
    <div className="flex flex-col">
      <div className="flex items-center justify-between border-b border-slate-200 pb-3">
        <div>
          <h3 className="text-base font-semibold text-secondary">Reception Conversation</h3>
          <p className="text-xs text-slate-500">
            Shared voice and text transcript for your current Care Plus session.
          </p>
        </div>
      </div>

      <div
        ref={scrollRef}
        role="log"
        aria-label="Conversation transcript"
        tabIndex={0}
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
        )}
      </div>
    </div>
  )
}
