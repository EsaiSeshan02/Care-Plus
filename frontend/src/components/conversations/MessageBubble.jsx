import { Bot, User } from 'lucide-react'
import { cn } from '@/lib/utils'

export function MessageBubble({ message }) {
  const isAI = message.speaker === 'ai'

  return (
    <div
      className={cn(
        'flex w-full gap-3',
        isAI ? 'justify-start' : 'justify-end'
      )}
    >
      {isAI && (
        <div className="mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-teal-200 bg-teal-50 text-teal-700">
          <Bot className="h-4 w-4" />
        </div>
      )}

      <div
        className={cn(
          'max-w-[82%] space-y-1 sm:max-w-[75%]',
          isAI ? 'items-start' : 'items-end text-right'
        )}
      >
        <div
          className={cn(
            'flex items-center gap-2 text-[11px] font-medium',
            isAI ? 'text-slate-500' : 'justify-end text-slate-500'
          )}
        >
          <span className={isAI ? 'text-teal-700' : 'text-sky-700'}>
            {isAI ? 'VoxMate AI' : 'Patient'}
          </span>
          <span aria-hidden="true">&middot;</span>
          <span className="tabular-nums text-slate-400">{message.timestamp}</span>
        </div>

        <div
          className={cn(
            'rounded-2xl px-4 py-2.5 text-left text-sm leading-relaxed shadow-2xs',
            isAI
              ? 'rounded-tl-sm border border-slate-200/80 bg-white text-slate-800'
              : 'rounded-tr-sm border border-sky-200/80 bg-sky-50 text-slate-900'
          )}
        >
          {message.text}
        </div>
      </div>

      {!isAI && (
        <div className="mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-sky-200 bg-sky-50 text-sky-700">
          <User className="h-4 w-4" />
        </div>
      )}
    </div>
  )
}
