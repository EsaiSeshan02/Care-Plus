import { cn } from '@/lib/utils'

export function MessageBubble({ message }) {
  const isAI = message.speaker === 'ai' || message.role === 'assistant'

  return (
    <div className={cn('flex flex-col gap-1', isAI ? 'items-start' : 'items-end')}>
      <div className="flex items-baseline gap-2 text-xs">
        <span className={cn('font-semibold', isAI ? 'text-secondary' : 'text-primary-dark')}>
          {isAI ? 'Care Plus Receptionist' : 'You'}
        </span>
        {message.timestamp && <span className="tabular-nums text-slate-400">{message.timestamp}</span>}
      </div>
      <div
        className={cn(
          'max-w-[92%] rounded-2xl px-4 py-3 text-[15px] leading-relaxed shadow-xs',
          isAI
            ? 'rounded-tl-sm border border-slate-200 bg-slate-50 text-slate-800'
            : 'rounded-tr-sm bg-primary text-white'
        )}
      >
        <p className="whitespace-pre-line">{message.text}</p>
        {message.data?.sources?.length > 0 && (
          <p className="mt-2 border-t border-slate-200/80 pt-2 text-xs text-slate-500">
            Sources: {message.data.sources.map((s) => s.source).join(', ')}
          </p>
        )}
      </div>
    </div>
  )
}
