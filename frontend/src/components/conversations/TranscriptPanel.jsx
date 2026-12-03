import { MessageSquareText } from 'lucide-react'
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
} from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { MessageBubble } from './MessageBubble'

export function TranscriptPanel({
  title = 'Session Transcript',
  subtitle = 'Real-time patient and VoxMate AI dialogue',
  messages = [],
  badgeLabel,
}) {
  return (
    <Card className="flex h-full flex-col">
      <CardHeader className="flex flex-row items-center justify-between gap-3 border-b border-slate-100 pb-4">
        <div className="flex items-center gap-2.5">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-slate-100 text-slate-600">
            <MessageSquareText className="h-4 w-4" />
          </div>
          <div>
            <CardTitle className="text-base">{title}</CardTitle>
            <CardDescription className="text-xs">{subtitle}</CardDescription>
          </div>
        </div>

        {badgeLabel && (
          <Badge variant="outline" className="shrink-0">
            {badgeLabel}
          </Badge>
        )}
      </CardHeader>

      <CardContent className="flex-1 p-0">
        <div className="vox-scrollbar flex max-h-[380px] min-h-[260px] flex-col gap-4 overflow-y-auto bg-slate-50/50 p-5">
          {messages.length === 0 ? (
            <div className="flex flex-1 flex-col items-center justify-center py-10 text-center">
              <p className="text-sm font-medium text-slate-600">
                No transcript messages yet
              </p>
              <p className="mt-1 max-w-xs text-xs text-slate-400">
                Start a voice session to capture patient and AI receptionist dialogue here.
              </p>
            </div>
          ) : (
            messages.map((msg) => <MessageBubble key={msg.id} message={msg} />)
          )}
        </div>
      </CardContent>
    </Card>
  )
}
