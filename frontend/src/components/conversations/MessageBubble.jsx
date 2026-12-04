import { cn } from '@/lib/utils'

export function MessageBubble({ message }) {
<<<<<<< HEAD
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
=======
  const isAI = message.speaker === 'ai'
  const isPartial = message.status === 'partial'

  return (
    <div className={cn('flex flex-col gap-1.5', isAI ? 'items-start' : 'items-end')}>
      <div className="flex items-baseline gap-2.5 text-xs">
        <span className={cn('font-medium', isAI ? 'text-ember-soft' : 'text-cream')}>
          {isAI ? 'VoxMate' : 'You'}
        </span>
        <span className="tabular-nums text-dust">{message.timestamp}</span>
      </div>
      <p
        className={cn(
          'max-w-[34rem] text-[16px] leading-relaxed transition-opacity duration-200',
          isPartial && 'opacity-75',
          isAI
            ? 'text-cream'
            : 'rounded-2xl rounded-tr-md border border-white/12 px-4 py-2.5 text-cream/90'
        )}
      >
        {message.text}
      </p>
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    </div>
  )
}
