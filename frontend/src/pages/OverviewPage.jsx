import { WelcomeBanner } from '@/components/dashboard/WelcomeBanner'
import { VoiceInteractionCard } from '@/components/voice/VoiceInteractionCard'
import { TranscriptPanel } from '@/components/conversations/TranscriptPanel'
import { RecentConversationsList } from '@/components/conversations/RecentConversationsList'
import { AppointmentConfirmationCard } from '@/components/appointments/AppointmentConfirmationCard'
import { SAMPLE_CONVERSATIONS } from '@/services/sampleData'

export function OverviewPage({ voiceAgent, onInspectConversation }) {
  return (
    <div className="space-y-6">
      <WelcomeBanner />

      {/* Hidden by default; displays only after verified backend appointment confirmation */}
      <AppointmentConfirmationCard
        appointment={voiceAgent.verifiedAppointment}
        onDismiss={voiceAgent.dismissAppointment}
      />

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
        <div className="xl:col-span-7">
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

        <div className="xl:col-span-5">
          <TranscriptPanel
            title="Live Session Transcript"
            subtitle="Active receptionist conversation feed"
            messages={voiceAgent.messages}
            badgeLabel="Active Desk"
          />
        </div>
      </div>

      <RecentConversationsList
        conversations={SAMPLE_CONVERSATIONS}
        onSelectConversation={onInspectConversation}
      />
    </div>
  )
}
