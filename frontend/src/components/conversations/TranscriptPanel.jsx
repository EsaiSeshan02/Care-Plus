import { useEffect, useRef } from 'react'
import { MessageBubble } from './MessageBubble'

export function TranscriptPanel({ messages = [] }) {
  const scrollRef = useRef(null)

  useEffect(() => {
    const el = scrollRef.current
    if (el) el.scrollTop = el.scrollHeight
  }, [messages])

  return (
    <div className="flex flex-col">
      <h3 className="text-lg font-medium tracking-[-0.02em] text-cream">Transcript</h3>
      <p className="mt-1 text-sm text-sand">Your conversation appears here as it happens.</p>

      <div
        ref={scrollRef}
        role="log"
        aria-label="Conversation transcript"
        tabIndex={0}
        className="vox-scrollbar mt-6 flex max-h-[420px] min-h-[200px] flex-col gap-7 overflow-y-auto rounded-sm pr-2 outline-none focus-visible:ring-2 focus-visible:ring-ember/60"
      >
        {messages.length === 0 ? (
          <p className="my-auto py-10 text-sm text-dust">
            No messages yet. Start a conversation and the transcript will appear here.
          </p>
        ) : (
          messages.map((msg) => <MessageBubble key={msg.id} message={msg} />)
        )}
      </div>
    </div>
  )
}
