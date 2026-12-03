import { cn } from '@/lib/utils'

export function MessageBubble({ message }) {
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
    </div>
  )
}
