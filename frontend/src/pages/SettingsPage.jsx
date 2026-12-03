import { useState } from 'react'
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
} from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Switch } from '@/components/ui/switch'
import { CLINIC_PROFILE } from '@/services/sampleData'

export function SettingsPage() {
  const [autoTranscript, setAutoTranscript] = useState(true)
  const [verifiedBookingOnly, setVerifiedBookingOnly] = useState(true)
  const [noiseSuppression, setNoiseSuppression] = useState(true)

  return (
    <div className="max-w-3xl space-y-6">
      <Card>
        <CardHeader className="border-b border-slate-100 pb-4">
          <div className="flex items-center justify-between gap-3">
            <div>
              <CardTitle>Clinic Identity</CardTitle>
              <CardDescription className="mt-0.5">
                Workspace metadata for the CarePlus Clinic receptionist console.
              </CardDescription>
            </div>
            <Badge variant="teal">Active Workspace</Badge>
          </div>
        </CardHeader>
        <CardContent className="grid grid-cols-1 gap-4 pt-5 sm:grid-cols-2">
          <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4">
            <p className="text-xs font-medium text-slate-500">Clinic Name</p>
            <p className="mt-1 text-sm font-semibold text-slate-900">
              {CLINIC_PROFILE.name}
            </p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4">
            <p className="text-xs font-medium text-slate-500">Department</p>
            <p className="mt-1 text-sm font-semibold text-slate-900">
              {CLINIC_PROFILE.department}
            </p>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="border-b border-slate-100 pb-4">
          <CardTitle>Receptionist UI Preferences</CardTitle>
          <CardDescription className="mt-0.5">
            Local interface preferences. Backend voice transport and scheduling APIs are not connected yet.
          </CardDescription>
        </CardHeader>
        <CardContent className="divide-y divide-slate-100 pt-2">
          <div className="flex items-center justify-between gap-4 py-4">
            <div>
              <p className="text-sm font-medium text-slate-900">
                Show Live Transcript Panel
              </p>
              <p className="text-xs text-slate-500">
                Display turn-by-turn patient and AI message bubbles during sessions.
              </p>
            </div>
            <Switch
              checked={autoTranscript}
              onCheckedChange={setAutoTranscript}
              aria-label="Toggle live transcript panel"
            />
          </div>

          <div className="flex items-center justify-between gap-4 py-4">
            <div>
              <p className="text-sm font-medium text-slate-900">
                Strict Verified Appointment Cards
              </p>
              <p className="text-xs text-slate-500">
                Only display appointment confirmations after verified backend success.
              </p>
            </div>
            <Switch
              checked={verifiedBookingOnly}
              onCheckedChange={setVerifiedBookingOnly}
              aria-label="Toggle strict verified appointment cards"
            />
          </div>

          <div className="flex items-center justify-between gap-4 py-4">
            <div>
              <p className="text-sm font-medium text-slate-900">
                Clinic Microphone Noise Filter
              </p>
              <p className="text-xs text-slate-500">
                Placeholder preference for future WebRTC / LiveKit audio capture.
              </p>
            </div>
            <Switch
              checked={noiseSuppression}
              onCheckedChange={setNoiseSuppression}
              aria-label="Toggle clinic microphone noise filter"
            />
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
