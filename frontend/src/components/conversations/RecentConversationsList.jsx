import { Clock, ChevronRight, Stethoscope } from 'lucide-react'
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
} from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { cn } from '@/lib/utils'

export function RecentConversationsList({
  conversations = [],
  selectedId,
  onSelectConversation,
}) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between gap-4 border-b border-slate-100 pb-4">
        <div>
          <CardTitle className="text-base">Recent Conversations</CardTitle>
          <CardDescription className="mt-0.5 text-xs">
            Latest CarePlus Clinic receptionist interactions
          </CardDescription>
        </div>
        <Badge variant="amber" className="shrink-0">
          Sample Data
        </Badge>
      </CardHeader>

      <CardContent className="divide-y divide-slate-100 p-0">
        {conversations.map((conv) => {
          const isSelected = selectedId === conv.id
          return (
            <button
              key={conv.id}
              type="button"
              onClick={() => onSelectConversation && onSelectConversation(conv)}
              className={cn(
                'flex w-full items-center justify-between gap-4 px-6 py-4 text-left transition-colors cursor-pointer',
                isSelected ? 'bg-teal-50/50' : 'hover:bg-slate-50/80'
              )}
            >
              <div className="min-w-0 flex-1">
                <div className="flex flex-wrap items-center gap-2">
                  <p className="truncate text-sm font-semibold text-slate-900">
                    {conv.patientName}
                  </p>
                  <Badge variant="outline" className="text-[11px]">
                    {conv.outcome}
                  </Badge>
                </div>

                <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-slate-500">
                  <span>{conv.intent}</span>
                  <span aria-hidden="true">&middot;</span>
                  <span className="inline-flex items-center gap-1">
                    <Stethoscope className="h-3 w-3 text-teal-600" />
                    {conv.doctor}
                  </span>
                </div>
              </div>

              <div className="flex shrink-0 items-center gap-3">
                <div className="text-right">
                  <p className="tabular-nums text-xs font-medium text-slate-700">
                    {conv.timestamp}
                  </p>
                  <p className="mt-0.5 inline-flex items-center gap-1 tabular-nums text-[11px] text-slate-400">
                    <Clock className="h-3 w-3" />
                    {conv.duration}
                  </p>
                </div>
                {onSelectConversation && (
                  <ChevronRight className="h-4 w-4 text-slate-400" />
                )}
              </div>
            </button>
          )
        })}
      </CardContent>
    </Card>
  )
}
