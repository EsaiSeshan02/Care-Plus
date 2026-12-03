import { AudioWaveform, ShieldCheck } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { CLINIC_PROFILE } from '@/services/sampleData'

export function WelcomeBanner() {
  return (
    <section className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-[0_1px_2px_rgba(15,23,42,0.03)]">
      <div className="flex flex-col justify-between gap-4 md:flex-row md:items-center">
        <div className="space-y-1.5">
          <div className="flex flex-wrap items-center gap-2">
            <Badge variant="teal">
              <AudioWaveform className="h-3 w-3" />
              <span>AI Receptionist</span>
            </Badge>
            <Badge variant="blue">{CLINIC_PROFILE.department}</Badge>
          </div>

          <h2 className="font-display text-xl font-semibold tracking-tight text-slate-900 sm:text-2xl">
            Welcome to {CLINIC_PROFILE.name} Voice Desk
          </h2>
          <p className="max-w-2xl text-sm leading-relaxed text-slate-600">
            VoxMate AI handles patient call intake, appointment scheduling inquiries,
            and clinic guidance with calm, structured voice assistance.
          </p>
        </div>

        <div className="flex shrink-0 items-center gap-2.5 rounded-xl border border-slate-200 bg-slate-50 px-4 py-3">
          <ShieldCheck className="h-5 w-5 text-teal-600" />
          <div>
            <p className="text-xs font-semibold text-slate-800">
              {CLINIC_PROFILE.agentName}
            </p>
            <p className="text-[11px] text-slate-500">
              {CLINIC_PROFILE.agentSubtitle}
            </p>
          </div>
        </div>
      </div>
    </section>
  )
}
