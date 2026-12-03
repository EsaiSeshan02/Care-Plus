import { VoiceInteractionCard } from '@/components/voice/VoiceInteractionCard'
import { TranscriptPanel } from '@/components/conversations/TranscriptPanel'
import { AppointmentConfirmationCard } from '@/components/appointments/AppointmentConfirmationCard'

export function VoiceAgentPage({ voiceAgent }) {
  return (
    <div className="space-y-6">
      <AppointmentConfirmationCard
        appointment={voiceAgent.verifiedAppointment}
        onDismiss={voiceAgent.dismissAppointment}
      />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="lg:col-span-7">
          <VoiceInteractionCard
            voiceState={voiceAgent.voiceState}
            isMuted={voiceAgent.isMuted}
            errorMessage={voiceAgent.errorMessage}
            onStartSession={voiceAgent.startSession}
            onEndSession={voiceAgent.endSession}
            onToggleMute={voiceAgent.toggleMute}
            onSelectVoiceState={voiceAgent.selectVoiceState}
          />
        </div>

        <div className="lg:col-span-5">
          <TranscriptPanel
            title="Live Session Transcript"
            subtitle="Patient and VoxMate AI turn-by-turn log"
            messages={voiceAgent.messages}
            badgeLabel="Voice Session"
          />
        </div>
      </div>
    </div>
  )
}
